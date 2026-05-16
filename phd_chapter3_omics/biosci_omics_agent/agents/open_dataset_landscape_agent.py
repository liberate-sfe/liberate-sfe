"""Thesis-aligned open dataset landscape agent."""

from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from agents import safe_write_csv
from agents.dataset_discovery_agent import DatasetDiscoveryAgent


class OpenDatasetLandscapeAgent:
    """Verify seeded public datasets and align them to the thesis plan."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        thesis_plan: dict[str, Any],
        dataset_seeds: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.thesis_plan = thesis_plan
        self.dataset_seeds = dataset_seeds
        self.logger = logger or logging.getLogger(__name__)
        self.session = requests.Session()
        self.timeout = int(config.get("request_timeout_seconds", 30))
        self.rate_limit_seconds = float(config.get("rate_limit_seconds", 0.7))
        self.helper = DatasetDiscoveryAgent(
            project_root,
            config,
            {"core_terms": []},
            {"live_sources": {}, "prepared_search_sources": []},
            logger,
        )

    def run(self) -> pd.DataFrame:
        """Build and save a thesis-aligned open dataset candidate table."""
        rows = []
        for seed in self.dataset_seeds.get("geo_accessions", []):
            rows.append(self.verify_geo_seed(seed))
            time.sleep(self.rate_limit_seconds)
        for seed in self.dataset_seeds.get("non_geo_sources", []):
            rows.append(self.non_geo_seed_to_row(seed))

        df = pd.DataFrame(rows)
        if not df.empty:
            df = df.sort_values(
                by=["priority_score", "accession"],
                ascending=[False, True],
            ).reset_index(drop=True)
            df["landscape_rank"] = df.index + 1
        safe_write_csv(
            df,
            [
                self.project_root / "grs3_open_dataset_candidates.csv",
                self.project_root / "data" / "inventory" / "grs3_open_dataset_candidates.csv",
            ],
        )
        self.write_report(df)
        return df

    def verify_geo_seed(self, seed: dict[str, Any]) -> dict[str, Any]:
        """Verify one GEO accession through NCBI E-utilities."""
        accession = str(seed.get("accession", "")).strip()
        row = self.base_seed_row(seed, database="GEO")
        if not accession:
            row.update({"verification_status": "Missing accession"})
            return row

        record = self.fetch_geo_summary(accession)
        if not record:
            row.update(
                {
                    "verification_status": "Not verified by NCBI GEO E-utilities",
                    "source_link": f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={accession}",
                }
            )
            return row

        title = str(record.get("title", ""))
        summary = str(record.get("summary", ""))
        samples_text = self.helper._sample_titles(record)
        text = f"{title} {summary} {samples_text}"
        publication = self.helper._extract_publication(record, text)
        source_link = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={accession}"
        supplementary_url = self.geo_supplementary_url(accession)

        row.update(
            {
                "verification_status": "Verified by NCBI GEO E-utilities",
                "database": "GEO",
                "source_link": source_link,
                "title": title,
                "summary_excerpt": summary[:600],
                "species": self.helper._normalise_species(record.get("taxon", ""), text),
                "data_type": self.helper._infer_data_type(text),
                "chemical_or_stressor": self.helper._infer_stressor(
                    str(seed.get("reason", "")), text
                ),
                "exposure_dose": self.helper._extract_exposure_dose(text),
                "exposure_duration": self.helper._extract_exposure_duration(text),
                "control_available": self.helper._infer_control_available(text),
                "sample_size": self.helper._extract_sample_size(record, text),
                "platform": str(record.get("gpl", "") or record.get("platform", "")),
                "processed_data_available": self.helper._infer_processed_available(record, text),
                "raw_data_available": self.helper._infer_raw_available(record, text),
                "phenotype_available": self.helper._infer_phenotype_available(text),
                "supplementary_file_types": str(record.get("suppfile", "")),
                "geo_ftp_link": str(record.get("ftplink", "")),
                "geo_supplementary_url": supplementary_url,
                "bioproject": str(record.get("bioproject", "")),
                **publication,
            }
        )
        row["priority_score"] = self.score_landscape_row(row)
        row["recommended_use"] = self.recommended_use(row)
        return row

    def fetch_geo_summary(self, accession: str) -> dict[str, Any] | None:
        """Fetch a GEO summary record for a GSE accession."""
        search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
        summary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
        params = {
            "db": "gds",
            "term": f"{accession}[Accession]",
            "retmode": "json",
            "retmax": 1,
            "tool": "biosci_omics_agent",
        }
        try:
            search = self.session.get(search_url, params=params, timeout=self.timeout)
            search.raise_for_status()
            ids = json.loads(search.content.decode("utf-8")).get("esearchresult", {}).get(
                "idlist", []
            )
            if not ids:
                return None
            time.sleep(self.rate_limit_seconds)
            summary = self.session.get(
                summary_url,
                params={
                    "db": "gds",
                    "id": ",".join(ids),
                    "retmode": "json",
                    "tool": "biosci_omics_agent",
                },
                timeout=self.timeout,
            )
            summary.raise_for_status()
            payload = json.loads(summary.content.decode("utf-8"))
            uid = payload.get("result", {}).get("uids", [""])[0]
            record = payload.get("result", {}).get(uid)
            return record if isinstance(record, dict) else None
        except (requests.RequestException, json.JSONDecodeError, IndexError) as exc:
            self.logger.warning("Failed to verify GEO accession %s: %s", accession, exc)
            return None

    def non_geo_seed_to_row(self, seed: dict[str, Any]) -> dict[str, Any]:
        """Represent non-GEO sources as traceable manual-verification rows."""
        row = self.base_seed_row(seed, database=str(seed.get("database", "External")))
        row.update(
            {
                "verification_status": "Traceable source link; manual/API-specific verification needed",
                "source_link": seed.get("source_link", ""),
                "title": seed.get("accession", ""),
                "summary_excerpt": seed.get("reason", ""),
                "species": "Multiple or source-specific",
                "data_type": "source-specific",
                "chemical_or_stressor": "chemical exposure",
                "processed_data_available": "Unknown",
                "raw_data_available": "Unknown",
                "phenotype_available": "Unknown",
                "priority_score": self.score_landscape_row(seed),
                "recommended_use": "Manual follow-up source for thesis planning",
            }
        )
        return row

    def base_seed_row(self, seed: dict[str, Any], database: str) -> dict[str, Any]:
        """Create stable fields shared by verified and manual rows."""
        return {
            "accession": seed.get("accession", ""),
            "database": database,
            "thesis_relevance": seed.get("thesis_relevance", ""),
            "seed_reason": seed.get("reason", ""),
            "source_link": "",
            "verification_status": "Not yet verified",
            "title": "",
            "summary_excerpt": "",
            "species": "",
            "data_type": "",
            "chemical_or_stressor": "",
            "exposure_dose": "",
            "exposure_duration": "",
            "control_available": "",
            "sample_size": "",
            "platform": "",
            "processed_data_available": "",
            "raw_data_available": "",
            "phenotype_available": "",
            "supplementary_file_types": "",
            "geo_ftp_link": "",
            "geo_supplementary_url": "",
            "bioproject": "",
            "pmid": "",
            "doi": "",
            "paper_link": "",
            "publication_link": "",
            "priority_score": 0,
            "recommended_use": "",
        }

    def score_landscape_row(self, row: dict[str, Any]) -> float:
        """Score dataset usefulness for the current GRS3 plan."""
        text = " ".join(str(value) for value in row.values()).lower()
        score = 0.0
        if "chapter 3" in text:
            score += 3
        if "chapter 5" in text or "daphnia magna" in text:
            score += 3
        if "chapter 4" in text or "spatial" in text or "phenotype" in text:
            score += 2
        if "verified by ncbi" in text or "traceable source" in text:
            score += 2
        if str(row.get("processed_data_available", "")).lower() == "yes":
            score += 2
        if str(row.get("control_available", "")).lower() == "yes":
            score += 1
        if re.search(r"\d", str(row.get("sample_size", ""))):
            score += 1
        return score

    def recommended_use(self, row: dict[str, Any]) -> str:
        """Describe how the dataset should be used in thesis planning."""
        text = " ".join(str(value) for value in row.values()).lower()
        if "daphnia magna" in text and str(row.get("processed_data_available", "")).lower() == "yes":
            return "High-priority Daphnia candidate for first reproducible analysis or transfer chapter."
        if "daphnia magna" in text:
            return "Daphnia candidate; verify processed files and metadata before analysis."
        if "single-cell" in text or "spatial" in text:
            return "Resolution-comparison or method-development candidate for Chapter 3/4."
        if "drugmatrix" in text or "l1000" in text or "tg-gates" in text:
            return "Data-rich toxicogenomics reference for Chapter 3."
        return "Background or secondary candidate after manual verification."

    def geo_supplementary_url(self, accession: str) -> str:
        """Construct the standard GEO supplementary directory URL."""
        match = re.match(r"^GSE(\d+)$", accession.upper())
        if not match:
            return ""
        digits = match.group(1)
        prefix = f"GSE{digits[:-3]}nnn" if len(digits) > 3 else "GSEnnn"
        return f"https://ftp.ncbi.nlm.nih.gov/geo/series/{prefix}/{accession.upper()}/suppl/"

    def write_report(self, df: pd.DataFrame) -> None:
        """Write a supervisor-readable dataset landscape report."""
        path = self.project_root / "reports" / "grs3_open_dataset_landscape.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# GRS3 Open Dataset Landscape",
            "",
            f"Thesis: {self.thesis_plan.get('thesis_title', '')}",
            f"Student: {self.thesis_plan.get('student', '')}",
            "",
            "This report lists public-source dataset candidates aligned to the current GRS3 thesis plan. Accessions were checked against official metadata where supported; rows still require manual source-record confirmation before analysis.",
            "",
        ]
        if df.empty:
            lines.append("No dataset candidates were generated.")
        else:
            lines.extend(
                [
                    "## Highest Priority Candidates",
                    "",
                    "| Rank | Accession | Species | Data type | Thesis relevance | Evidence | Recommended use |",
                    "| ---: | --- | --- | --- | --- | --- | --- |",
                ]
            )
            for _, row in df.head(12).iterrows():
                evidence = []
                if row.get("processed_data_available"):
                    evidence.append(f"processed={row.get('processed_data_available')}")
                if row.get("control_available"):
                    evidence.append(f"control={row.get('control_available')}")
                if row.get("sample_size"):
                    evidence.append(f"n={row.get('sample_size')}")
                if row.get("pmid"):
                    evidence.append(f"PMID {row.get('pmid')}")
                lines.append(
                    f"| {row.get('landscape_rank', '')} | [{row.get('accession', '')}]({row.get('source_link', '')}) | "
                    f"{row.get('species', '')} | {row.get('data_type', '')} | "
                    f"{row.get('thesis_relevance', '')} | {'; '.join(evidence)} | "
                    f"{row.get('recommended_use', '')} |"
                )

            lines.extend(
                [
                    "",
                    "## Chapter Mapping",
                    "",
                ]
            )
            for chapter in ["Chapter 3", "Chapter 4", "Chapter 5"]:
                chapter_df = df[df["thesis_relevance"].fillna("").str.contains(chapter, case=False)]
                lines.extend([f"### {chapter}", ""])
                if chapter_df.empty:
                    lines.append("No candidates currently mapped.")
                else:
                    for _, row in chapter_df.head(10).iterrows():
                        lines.append(
                            f"- {row.get('accession', '')}: {row.get('title', '')[:160]}"
                        )
                lines.append("")

            lines.extend(
                [
                    "## Immediate Dataset Actions",
                    "",
                    "1. Prioritise Daphnia datasets with processed files and exposure metadata for Chapter 3/5.",
                    "2. Keep data-rich mammalian/fish/human systems as reference resources for signature learning and pathway interpretation.",
                    "3. Treat spatial/imaging resources as Chapter 4 method-development candidates unless they include chemical exposure and phenotype anchors.",
                    "4. Record uncertainty for all cross-species, AOP, and mixture claims.",
                ]
            )
        path.write_text("\n".join(lines), encoding="utf-8")

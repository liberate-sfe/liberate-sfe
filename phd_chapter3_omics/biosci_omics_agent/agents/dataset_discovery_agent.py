"""Dataset discovery agent for public chemical-exposure omics metadata."""

from __future__ import annotations

import json
import logging
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import pandas as pd
import requests

from agents import INVENTORY_COLUMNS, empty_inventory, ensure_inventory_columns, safe_write_csv


class DatasetDiscoveryAgent:
    """Find candidate public omics datasets without downloading raw data."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        search_terms: dict[str, Any],
        data_sources: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.search_terms = search_terms
        self.data_sources = data_sources
        self.logger = logger or logging.getLogger(__name__)
        self.session = requests.Session()
        self.timeout = int(config.get("request_timeout_seconds", 30))
        self.rate_limit_seconds = float(config.get("rate_limit_seconds", 0.34))
        self.max_request_retries = int(config.get("max_request_retries", 3))
        self.max_results = int(
            config.get("discovery", {}).get("max_results_per_term_per_source", 3)
        )
        self._last_request_time = 0.0

    def run(self) -> pd.DataFrame:
        """Run discovery using configured core search terms and save inventory outputs."""
        terms = self.search_terms.get("core_terms", [])
        inventory_df, query_log_df = self.discover_terms(
            terms=terms,
            context_label="core",
            id_prefix="CH3",
        )
        self._save_inventory(inventory_df)
        self._save_query_log(query_log_df, "repository_search_queries.csv")
        return inventory_df

    def discover_terms(
        self,
        terms: list[str],
        context_label: str,
        id_prefix: str,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Search live sources and prepare follow-up searches for a list of terms."""
        rows: list[dict[str, Any]] = []
        query_log_rows: list[dict[str, Any]] = []

        for term in terms:
            if self._source_enabled("geo"):
                rows.extend(self.search_geo(term))
            if self._source_enabled("sra"):
                rows.extend(self.search_sra(term))
            if self._source_enabled("biostudies"):
                rows.extend(self.search_biostudies(term))
            query_log_rows.extend(self.prepare_repository_searches(term, context_label))

        inventory_df = self._rows_to_inventory(rows, id_prefix=id_prefix)
        query_log_df = pd.DataFrame(query_log_rows)
        return inventory_df, query_log_df

    def search_geo(self, term: str) -> list[dict[str, Any]]:
        """Search NCBI GEO DataSets through E-utilities."""
        ids = self._ncbi_esearch("gds", term)
        if not ids:
            return []
        summaries = self._ncbi_esummary("gds", ids)
        rows: list[dict[str, Any]] = []
        for record in summaries:
            accession = self._first_value(record, ["accession", "Accession", "gse"])
            if not accession:
                continue
            accession = str(accession).strip()
            title = self._first_value(record, ["title", "Title"]) or ""
            summary = self._first_value(record, ["summary", "Summary"]) or ""
            samples_text = self._sample_titles(record)
            text = f"{title} {summary} {term} {samples_text}"
            publication = self._extract_publication(record, text)
            row = self._base_row(
                database="GEO",
                accession=accession,
                source_link=f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={accession}",
                title=title,
                summary=summary,
                term=term,
            )
            row.update(
                {
                    "species": self._normalise_species(
                        self._first_value(record, ["taxon", "taxa", "organism"]), text
                    ),
                    "tissue_or_cell_type": self._infer_tissue_or_cell_type(text),
                    "data_type": self._infer_data_type(text),
                    "chemical_or_stressor": self._infer_stressor(term, text),
                    "exposure_dose": self._extract_exposure_dose(text),
                    "exposure_duration": self._extract_exposure_duration(text),
                    "control_available": self._infer_control_available(text),
                    "sample_size": self._extract_sample_size(record, text),
                    "platform": self._stringify(
                        self._first_value(record, ["GPL", "gpl", "platform", "Platform"])
                    ),
                    "raw_data_available": self._infer_raw_available(record, text),
                    "processed_data_available": self._infer_processed_available(record, text),
                    "phenotype_available": self._infer_phenotype_available(text),
                    "spatial_information_available": "Yes"
                    if "spatial" in text.lower()
                    else "No",
                    "relevance_to_chapter3": self._infer_chapter3_relevance(text),
                    "relevance_to_daphnia_transfer": self._infer_daphnia_relevance(text),
                    "limitations": (
                        "Metadata-only GEO result; dose, duration, controls, and "
                        "processed matrix availability require source-record curation."
                    ),
                    "supplementary_file_types": self._stringify(
                        self._first_value(record, ["suppfile", "supplementary_file_types"])
                    ),
                    "ftp_link": self._stringify(self._first_value(record, ["ftplink"])),
                    "bioproject": self._stringify(self._first_value(record, ["bioproject"])),
                    **publication,
                }
            )
            rows.append(row)
        return rows

    def search_sra(self, term: str) -> list[dict[str, Any]]:
        """Search NCBI SRA through E-utilities and keep metadata-level records."""
        ids = self._ncbi_esearch("sra", term)
        if not ids:
            return []
        summaries = self._ncbi_esummary("sra", ids)
        rows: list[dict[str, Any]] = []
        for record in summaries:
            text_blob = " ".join(self._stringify(value) for value in record.values())
            accession = self._extract_accession(text_blob)
            if not accession:
                continue
            title = self._first_value(record, ["title", "Title"]) or ""
            summary = self._first_value(record, ["summary", "Summary"]) or text_blob[:500]
            text = f"{title} {summary} {term} {text_blob}"
            publication = self._extract_publication(record, text)
            row = self._base_row(
                database="SRA",
                accession=accession,
                source_link=f"https://www.ncbi.nlm.nih.gov/sra/?term={quote_plus(accession)}",
                title=title,
                summary=summary,
                term=term,
            )
            row.update(
                {
                    "species": self._normalise_species("", text),
                    "tissue_or_cell_type": self._infer_tissue_or_cell_type(text),
                    "data_type": self._infer_data_type(text),
                    "chemical_or_stressor": self._infer_stressor(term, text),
                    "exposure_dose": self._extract_exposure_dose(text),
                    "exposure_duration": self._extract_exposure_duration(text),
                    "control_available": self._infer_control_available(text),
                    "sample_size": self._extract_sample_size(record, text),
                    "platform": self._infer_platform(text),
                    "raw_data_available": "Yes",
                    "processed_data_available": "Unknown",
                    "phenotype_available": self._infer_phenotype_available(text),
                    "spatial_information_available": "Yes"
                    if "spatial" in text.lower()
                    else "No",
                    "relevance_to_chapter3": self._infer_chapter3_relevance(text),
                    "relevance_to_daphnia_transfer": self._infer_daphnia_relevance(text),
                    "limitations": (
                        "SRA metadata result; raw runs may be large and are not "
                        "downloaded. Processed matrices may need GEO/BioProject follow-up."
                    ),
                    **publication,
                }
            )
            rows.append(row)
        return rows

    def search_biostudies(self, term: str) -> list[dict[str, Any]]:
        """Search EMBL-EBI BioStudies/ArrayExpress metadata."""
        source = self.data_sources.get("live_sources", {}).get("biostudies", {})
        url = source.get("base_url", "https://www.ebi.ac.uk/biostudies/api/v1/search")
        params = {"query": term, "pageSize": self.max_results}
        payload = self._request_json(url, params=params, source_name="BioStudies")
        if not payload:
            return []
        items = self._extract_biostudies_items(payload)
        rows: list[dict[str, Any]] = []
        for item in items[: self.max_results]:
            accession = self._first_value(item, ["accession", "accno", "id"])
            if not accession:
                continue
            accession = str(accession).strip()
            title = self._first_value(item, ["title", "name", "description"]) or ""
            summary = self._first_value(item, ["description", "summary", "abstract"]) or ""
            text = f"{title} {summary} {term}"
            publication = self._extract_publication(item, text)
            row = self._base_row(
                database="BioStudies/ArrayExpress",
                accession=accession,
                source_link=f"https://www.ebi.ac.uk/biostudies/studies/{accession}",
                title=title,
                summary=summary,
                term=term,
            )
            row.update(
                {
                    "species": self._normalise_species("", text),
                    "tissue_or_cell_type": self._infer_tissue_or_cell_type(text),
                    "data_type": self._infer_data_type(text),
                    "chemical_or_stressor": self._infer_stressor(term, text),
                    "exposure_dose": self._extract_exposure_dose(text),
                    "exposure_duration": self._extract_exposure_duration(text),
                    "control_available": self._infer_control_available(text),
                    "sample_size": self._extract_sample_size(item, text),
                    "platform": self._infer_platform(text),
                    "raw_data_available": "Unknown",
                    "processed_data_available": "Unknown",
                    "phenotype_available": self._infer_phenotype_available(text),
                    "spatial_information_available": "Yes"
                    if "spatial" in text.lower()
                    else "No",
                    "relevance_to_chapter3": self._infer_chapter3_relevance(text),
                    "relevance_to_daphnia_transfer": self._infer_daphnia_relevance(text),
                    "limitations": (
                        "BioStudies search result; use the study page/API to confirm "
                        "assays, files, dose, and duration."
                    ),
                    **publication,
                }
            )
            rows.append(row)
        return rows

    def prepare_repository_searches(self, term: str, context_label: str) -> list[dict[str, Any]]:
        """Create traceable follow-up searches for sources not queried live yet."""
        prepared_rows: list[dict[str, Any]] = []
        generated_at = datetime.now(timezone.utc).isoformat()
        for source in self.data_sources.get("prepared_search_sources", []):
            template = source.get("url_template", "")
            if not template:
                continue
            prepared_rows.append(
                {
                    "generated_at_utc": generated_at,
                    "context": context_label,
                    "source": source.get("name", "Unknown source"),
                    "search_term": term,
                    "prepared_url": template.format(query=quote_plus(term)),
                    "notes": source.get("notes", ""),
                }
            )
        return prepared_rows

    def _source_enabled(self, name: str) -> bool:
        return bool(self.config.get("discovery", {}).get("sources", {}).get(name, False))

    def _save_inventory(self, inventory_df: pd.DataFrame) -> None:
        safe_write_csv(
            ensure_inventory_columns(inventory_df),
            [
                self.project_root / "data_inventory.csv",
                self.project_root / "data" / "inventory" / "data_inventory.csv",
            ],
        )

    def _save_query_log(self, query_log_df: pd.DataFrame, file_name: str) -> None:
        output_path = self.project_root / "data" / "inventory" / file_name
        output_path.parent.mkdir(parents=True, exist_ok=True)
        query_log_df.to_csv(output_path, index=False)

    def _rows_to_inventory(self, rows: list[dict[str, Any]], id_prefix: str) -> pd.DataFrame:
        if not rows:
            return empty_inventory()

        deduped: dict[tuple[str, str], dict[str, Any]] = {}
        for row in rows:
            accession = str(row.get("accession", "")).strip()
            database = str(row.get("database", "")).strip()
            if not accession or not database:
                continue
            key = (database.lower(), accession.upper())
            if key in deduped:
                existing_notes = deduped[key].get("evidence_notes", "")
                new_notes = row.get("evidence_notes", "")
                if new_notes and new_notes not in existing_notes:
                    deduped[key]["evidence_notes"] = f"{existing_notes} | {new_notes}"
                continue
            deduped[key] = row

        df = ensure_inventory_columns(pd.DataFrame(deduped.values()))
        if df.empty:
            return df
        df = df.reset_index(drop=True)
        df["dataset_id"] = [f"{id_prefix}-{index + 1:04d}" for index in range(len(df))]
        return df

    def _ncbi_esearch(self, db: str, term: str) -> list[str]:
        url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
        params = {
            "db": db,
            "term": term,
            "retmode": "json",
            "retmax": self.max_results,
            "tool": "biosci_omics_agent",
        }
        email = self.config.get("ncbi_email")
        if email:
            params["email"] = email
        payload = self._request_json(url, params=params, source_name=f"NCBI {db} esearch")
        return payload.get("esearchresult", {}).get("idlist", []) if payload else []

    def _ncbi_esummary(self, db: str, ids: list[str]) -> list[dict[str, Any]]:
        if not ids:
            return []
        url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
        params = {
            "db": db,
            "id": ",".join(ids),
            "retmode": "json",
            "tool": "biosci_omics_agent",
        }
        email = self.config.get("ncbi_email")
        if email:
            params["email"] = email
        payload = self._request_json(url, params=params, source_name=f"NCBI {db} esummary")
        if not payload:
            return []
        result = payload.get("result", {})
        uids = result.get("uids", [])
        return [result[uid] for uid in uids if isinstance(result.get(uid), dict)]

    def _request_json(
        self,
        url: str,
        params: dict[str, Any],
        source_name: str,
    ) -> dict[str, Any] | None:
        for attempt in range(1, self.max_request_retries + 1):
            self._rate_limit()
            try:
                response = self.session.get(url, params=params, timeout=self.timeout)
                if response.status_code == 429 and attempt < self.max_request_retries:
                    wait_seconds = self.rate_limit_seconds * (2**attempt)
                    self.logger.info(
                        "%s returned 429; backing off for %.1f seconds",
                        source_name,
                        wait_seconds,
                    )
                    time.sleep(wait_seconds)
                    continue
                response.raise_for_status()
                return json.loads(response.content.decode("utf-8"))
            except requests.RequestException as exc:
                if attempt < self.max_request_retries:
                    wait_seconds = self.rate_limit_seconds * (2**attempt)
                    self.logger.info(
                        "%s request failed on attempt %s/%s; retrying in %.1f seconds: %s",
                        source_name,
                        attempt,
                        self.max_request_retries,
                        wait_seconds,
                        exc,
                    )
                    time.sleep(wait_seconds)
                    continue
                self.logger.warning("%s request failed for %s: %s", source_name, params, exc)
            except json.JSONDecodeError as exc:
                self.logger.warning("%s returned non-JSON response: %s", source_name, exc)
                return None
        return None

    def _rate_limit(self) -> None:
        elapsed = time.monotonic() - self._last_request_time
        if elapsed < self.rate_limit_seconds:
            time.sleep(self.rate_limit_seconds - elapsed)
        self._last_request_time = time.monotonic()

    def _base_row(
        self,
        database: str,
        accession: str,
        source_link: str,
        title: Any,
        summary: Any,
        term: str,
    ) -> dict[str, str]:
        title_text = self._stringify(title)
        summary_text = self._stringify(summary)
        return {
            column: ""
            for column in INVENTORY_COLUMNS
        } | {
            "database": database,
            "accession": accession,
            "tissue_or_cell_type": self._infer_tissue_or_cell_type(
                f"{title_text} {summary_text}"
            ),
            "exposure_dose": "Not curated from search metadata",
            "exposure_duration": "Not curated from search metadata",
            "source_link": source_link,
            "evidence_notes": (
                f"Public metadata result from {database}; matched search term: "
                f"{term}; title: {title_text[:240]}"
            ),
        }

    def _first_value(self, record: dict[str, Any], keys: list[str]) -> Any:
        for key in keys:
            value = record.get(key)
            if value not in (None, "", []):
                return value
        return ""

    def _sample_titles(self, record: dict[str, Any], limit: int = 80) -> str:
        samples = record.get("samples")
        if not isinstance(samples, list):
            return ""
        titles = []
        for sample in samples[:limit]:
            if isinstance(sample, dict):
                titles.append(str(sample.get("title", "")))
            else:
                titles.append(str(sample))
        return " ".join(titles)

    def _stringify(self, value: Any) -> str:
        if value is None:
            return ""
        if isinstance(value, str):
            return value
        if isinstance(value, (list, tuple, dict)):
            return json.dumps(value, ensure_ascii=True)
        return str(value)

    def _extract_biostudies_items(self, payload: dict[str, Any]) -> list[dict[str, Any]]:
        candidate_keys = ["hits", "entries", "submissions", "data"]
        for key in candidate_keys:
            value = payload.get(key)
            if isinstance(value, list):
                return [item for item in value if isinstance(item, dict)]
            if isinstance(value, dict):
                nested_hits = value.get("hits") or value.get("entries") or value.get("data")
                if isinstance(nested_hits, list):
                    return [item for item in nested_hits if isinstance(item, dict)]
        return []

    def _extract_accession(self, text: str) -> str:
        patterns = [
            r"\bSRP\d+\b",
            r"\bSRA\d+\b",
            r"\bSRX\d+\b",
            r"\bSRR\d+\b",
            r"\bPRJNA\d+\b",
            r"\bGSE\d+\b",
            r"\bE-[A-Z]+-\d+\b",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return ""

    def _normalise_species(self, species_value: Any, text: str) -> str:
        combined = f"{self._stringify(species_value)} {text}".lower()
        species_patterns = [
            ("Daphnia magna", [r"daphnia magna"]),
            ("Daphnia pulex", [r"daphnia pulex"]),
            ("Danio rerio", [r"danio rerio", r"zebrafish"]),
            ("Rattus norvegicus", [r"rattus norvegicus", r"\brat\b", r"rats"]),
            ("Mus musculus", [r"mus musculus", r"\bmouse\b", r"\bmice\b"]),
            ("Homo sapiens", [r"homo sapiens", r"\bhuman\b", r"cell line"]),
            ("Caenorhabditis elegans", [r"caenorhabditis elegans", r"\bc\. elegans\b"]),
            ("Xenopus", [r"xenopus"]),
        ]
        for species, patterns in species_patterns:
            if any(re.search(pattern, combined) for pattern in patterns):
                return species
        raw_species = self._stringify(species_value).strip()
        return raw_species if raw_species else "Unknown"

    def _infer_data_type(self, text: str) -> str:
        lowered = text.lower()
        if any(token in lowered for token in ["spatial transcript", "visium", "spatial rna"]):
            return "spatial transcriptomics"
        if any(token in lowered for token in ["single-cell", "single cell", "scrna", "10x genomics"]):
            return "single-cell RNA-seq"
        if any(token in lowered for token in ["microarray", "arrayexpress", "affymetrix", "agilent"]):
            return "microarray"
        if any(token in lowered for token in ["rna-seq", "rnaseq", "transcriptome sequencing"]):
            return "bulk RNA-seq"
        if "transcriptom" in lowered or "gene expression" in lowered:
            return "transcriptomics (unspecified)"
        if "proteom" in lowered:
            return "proteomics"
        if "metabolom" in lowered:
            return "metabolomics"
        return "Unknown"

    def _infer_stressor(self, term: str, text: str) -> str:
        combined = f"{term} {text}".lower()
        stressor_patterns = [
            ("PFAS", ["pfas", "perfluoro"]),
            ("TCDD / dioxin", ["tcdd", "dioxin"]),
            ("pesticide", ["pesticide", "insecticide", "herbicide", "fungicide"]),
            ("heavy metal", ["heavy metal", "cadmium", "lead", "mercury", "arsenic", "chromium"]),
            ("endocrine disruptor", ["endocrine disruptor", "bisphenol", "estradiol", "phthalate"]),
            ("chemical exposure", ["chemical exposure", "toxicant", "toxicogenomic", "drug", "compound"]),
            ("environmental stress", ["effluent", "pollution", "contaminant", "environmental stress"]),
        ]
        for label, tokens in stressor_patterns:
            if any(token in combined for token in tokens):
                return label
        return "Unknown; search term may imply exposure"

    def _infer_control_available(self, text: str) -> str:
        lowered = text.lower()
        if any(token in lowered for token in ["control", "vehicle", "untreated", "baseline", "dmso"]):
            return "Yes"
        return "Unknown"

    def _infer_phenotype_available(self, text: str) -> str:
        lowered = text.lower()
        phenotype_terms = [
            "phenotype",
            "pathology",
            "histopathology",
            "survival",
            "mortality",
            "reproduction",
            "viability",
            "behavio",
            "development",
        ]
        return "Yes" if any(term in lowered for term in phenotype_terms) else "Unknown"

    def _infer_tissue_or_cell_type(self, text: str) -> str:
        lowered = text.lower()
        tissue_patterns = [
            ("liver", ["liver", "hepatic", "hepatocyte"]),
            ("kidney", ["kidney", "renal"]),
            ("embryo", ["embryo", "embryonic"]),
            ("whole organism/body", ["whole body", "whole organism", "whole animal"]),
            ("cell line", ["cell line", "a549", "mcf7", "hepg2", "k562"]),
            ("brain/neural", ["brain", "neural", "neuron"]),
            ("gill", ["gill"]),
            ("intestine/gut", ["intestine", "gut"]),
        ]
        for label, tokens in tissue_patterns:
            if any(token in lowered for token in tokens):
                return label
        return "Unknown"

    def _extract_sample_size(self, record: dict[str, Any], text: str) -> str:
        direct = self._first_value(
            record,
            ["n_samples", "samples", "sample_count", "sampleCount", "num_samples"],
        )
        if direct:
            return self._stringify(direct)
        match = re.search(r"(\d{1,6})\s+(samples|runs|experiments|libraries)", text, flags=re.I)
        if match:
            return match.group(1)
        return "Unknown"

    def _extract_exposure_duration(self, text: str) -> str:
        patterns = [
            r"\b\d+(?:\.\d+)?\s*(?:h|hr|hrs|hour|hours)\b",
            r"\b\d+(?:\.\d+)?\s*(?:day|days)\b",
            r"\b\d+(?:\.\d+)?\s+d\b",
            r"\b\d+(?:\.\d+)?\s*(?:wk|week|weeks)\b",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.I)
            if match:
                return match.group(0)
        return "Not curated from search metadata"

    def _extract_exposure_dose(self, text: str) -> str:
        unit = r"(?:\u00b5M|uM|nM|mM|M|mg/L|ug/L|\u00b5g/L|ng/L|g/L|ppm|ppb|%)"
        range_pattern = rf"\b\d+(?:\.\d+)?\s*(?:to|-)\s*\d+(?:\.\d+)?\s*{unit}\b"
        single_pattern = rf"\b\d+(?:\.\d+)?\s*{unit}\b"
        for pattern in [range_pattern, single_pattern]:
            match = re.search(pattern, text, flags=re.I)
            if match:
                return match.group(0).replace("\u00b5", "u").replace("\u03bc", "u")
        return "Not curated from search metadata"

    def _infer_processed_available(self, record: dict[str, Any], text: str) -> str:
        suppfile = self._stringify(self._first_value(record, ["suppfile", "supplementary_file_types"]))
        combined = f"{suppfile} {text}".lower()
        if any(token in combined for token in ["csv", "txt", "tsv", "matrix", "count", "xlsx", "xls"]):
            return "Yes"
        return "Unknown"

    def _infer_raw_available(self, record: dict[str, Any], text: str) -> str:
        combined = f"{self._stringify(record)} {text}".lower()
        if any(token in combined for token in ["bioproject", "sra", "fastq", "high throughput sequencing"]):
            return "Yes"
        return "Unknown"

    def _extract_publication(self, record: dict[str, Any], text: str) -> dict[str, str]:
        record_text = f"{self._stringify(record)} {text}"
        pmids: list[str] = []
        raw_pubmedids = record.get("pubmedids") or record.get("pubmed_ids") or record.get("pmid")
        if isinstance(raw_pubmedids, list):
            pmids.extend(str(item) for item in raw_pubmedids if str(item).strip())
        elif raw_pubmedids:
            pmids.extend(re.findall(r"\d{6,9}", str(raw_pubmedids)))
        pmids.extend(re.findall(r"\bPMID[:\s]*(\d{6,9})\b", record_text, flags=re.I))
        pmids = list(dict.fromkeys(pmids))

        doi_match = re.search(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b", record_text, flags=re.I)
        doi = doi_match.group(0).rstrip(".,);") if doi_match else ""
        publication_link = f"https://pubmed.ncbi.nlm.nih.gov/{pmids[0]}/" if pmids else ""
        if not publication_link and doi:
            publication_link = f"https://doi.org/{doi}"
        return {
            "pmid": "; ".join(pmids),
            "doi": doi,
            "paper_link": publication_link,
            "publication_link": publication_link,
        }

    def _infer_platform(self, text: str) -> str:
        lowered = text.lower()
        platform_patterns = [
            ("10x Genomics", ["10x genomics", "chromium"]),
            ("Illumina", ["illumina", "hiseq", "novaseq", "miseq", "nextseq"]),
            ("Affymetrix", ["affymetrix"]),
            ("Agilent", ["agilent"]),
            ("L1000", ["l1000", "luminex"]),
            ("Visium", ["visium"]),
        ]
        for platform, tokens in platform_patterns:
            if any(token in lowered for token in tokens):
                return platform
        return "Unknown"

    def _infer_chapter3_relevance(self, text: str) -> str:
        lowered = text.lower()
        has_omics = any(token in lowered for token in ["rna", "transcript", "expression", "microarray"])
        has_chemical = any(
            token in lowered
            for token in ["chemical", "toxic", "pesticide", "pfas", "metal", "dioxin", "drug", "exposure"]
        )
        if has_omics and has_chemical:
            return "High"
        if has_omics or has_chemical:
            return "Medium"
        return "Low"

    def _infer_daphnia_relevance(self, text: str) -> str:
        lowered = text.lower()
        if "daphnia magna" in lowered:
            return "High"
        if any(token in lowered for token in ["daphnia", "zebrafish", "danio", "ecotoxicology"]):
            return "Medium"
        if any(token in lowered for token in ["rat", "mouse", "human", "cell line"]):
            return "Low to medium"
        return "Unknown"

"""Metadata harmonisation agent."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import pandas as pd

from agents import INVENTORY_COLUMNS, ensure_inventory_columns, safe_write_csv, yes_no_unknown


class MetadataCurationAgent:
    """Clean and harmonise dataset-level metadata fields."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def run(self, inventory_df: pd.DataFrame) -> pd.DataFrame:
        """Curate inventory metadata and write a quality report."""
        curated = ensure_inventory_columns(inventory_df)
        if not curated.empty:
            curated = curated.copy()
            curated["species"] = curated["species"].map(self._standardise_species)
            curated["data_type"] = curated.apply(lambda row: self._standardise_data_type(row), axis=1)
            curated["chemical_or_stressor"] = curated["chemical_or_stressor"].map(
                self._standardise_stressor
            )
            curated["control_available"] = curated["control_available"].map(yes_no_unknown)
            curated["raw_data_available"] = curated["raw_data_available"].map(yes_no_unknown)
            curated["processed_data_available"] = curated["processed_data_available"].map(
                yes_no_unknown
            )
            curated["phenotype_available"] = curated["phenotype_available"].map(yes_no_unknown)
            curated["spatial_information_available"] = curated[
                "spatial_information_available"
            ].map(yes_no_unknown)
            curated["missing_metadata_fields"] = curated.apply(
                lambda row: "; ".join(self._missing_fields(row)), axis=1
            )
            curated["metadata_quality_score"] = curated.apply(self._quality_score, axis=1)
            curated["curation_notes"] = curated.apply(self._curation_notes, axis=1)

        safe_write_csv(
            curated,
            [
                self.project_root / "curated_metadata.csv",
                self.project_root / "data" / "metadata" / "curated_metadata.csv",
            ],
        )
        self._write_quality_report(curated)
        return curated

    def _standardise_species(self, value: Any) -> str:
        text = str(value or "").strip()
        lowered = text.lower()
        aliases = {
            "human": "Homo sapiens",
            "homo sapiens": "Homo sapiens",
            "mouse": "Mus musculus",
            "mus musculus": "Mus musculus",
            "rat": "Rattus norvegicus",
            "rattus norvegicus": "Rattus norvegicus",
            "zebrafish": "Danio rerio",
            "danio rerio": "Danio rerio",
            "daphnia magna": "Daphnia magna",
            "daphnia pulex": "Daphnia pulex",
        }
        return aliases.get(lowered, text if text else "Unknown")

    def _standardise_data_type(self, row: pd.Series) -> str:
        text = " ".join(
            str(row.get(field, ""))
            for field in ["data_type", "platform", "evidence_notes", "limitations"]
        ).lower()
        if "spatial" in text:
            return "spatial transcriptomics"
        if "single-cell" in text or "single cell" in text or "scrna" in text:
            return "single-cell RNA-seq"
        if "microarray" in text or "affymetrix" in text or "agilent" in text:
            return "microarray"
        if "rna-seq" in text or "rnaseq" in text:
            return "bulk RNA-seq"
        if "transcript" in text or "gene expression" in text:
            return "transcriptomics (unspecified)"
        return str(row.get("data_type", "")) or "Unknown"

    def _standardise_stressor(self, value: Any) -> str:
        text = str(value or "").strip()
        lowered = text.lower()
        if "pfas" in lowered or "perfluoro" in lowered:
            return "PFAS"
        if "tcdd" in lowered or "dioxin" in lowered:
            return "TCDD / dioxin"
        if "pesticide" in lowered:
            return "pesticide"
        if "metal" in lowered:
            return "heavy metal"
        if "endocrine" in lowered:
            return "endocrine disruptor"
        return text if text else "Unknown"

    def _missing_fields(self, row: pd.Series) -> list[str]:
        required_for_analysis = [
            "species",
            "data_type",
            "chemical_or_stressor",
            "exposure_dose",
            "exposure_duration",
            "control_available",
            "sample_size",
            "source_link",
        ]
        missing: list[str] = []
        for field in required_for_analysis:
            value = str(row.get(field, "")).strip().lower()
            if not value or value.startswith("unknown") or value.startswith("not curated"):
                missing.append(field)
        return missing

    def _quality_score(self, row: pd.Series) -> int:
        missing = len(self._missing_fields(row))
        score = max(0, 10 - missing)
        if yes_no_unknown(row.get("control_available")) == "Yes":
            score += 1
        if yes_no_unknown(row.get("processed_data_available")) == "Yes":
            score += 1
        if re.search(r"\d", str(row.get("sample_size", ""))):
            score += 1
        return min(score, 12)

    def _curation_notes(self, row: pd.Series) -> str:
        missing = self._missing_fields(row)
        if not missing:
            return "Metadata appears sufficient for first-pass screening."
        return "Needs manual curation for: " + ", ".join(missing)

    def _write_quality_report(self, curated: pd.DataFrame) -> None:
        path = self.project_root / "metadata_quality_report.md"
        lines = [
            "# Metadata Quality Report",
            "",
            f"Rows assessed: {len(curated)}",
            "",
        ]
        if curated.empty:
            lines.append("No records were available for metadata quality assessment.")
        else:
            lines.extend(
                [
                    f"Mean metadata quality score: {curated['metadata_quality_score'].mean():.2f}",
                    "",
                    "## Most Common Missing Fields",
                    "",
                ]
            )
            counts: dict[str, int] = {}
            for value in curated["missing_metadata_fields"].fillna(""):
                for field in [item.strip() for item in value.split(";") if item.strip()]:
                    counts[field] = counts.get(field, 0) + 1
            if counts:
                for field, count in sorted(counts.items(), key=lambda item: item[1], reverse=True):
                    lines.append(f"- {field}: {count}")
            else:
                lines.append("- No missing fields flagged.")
            lines.extend(["", "## Required Inventory Columns", ""])
            for column in INVENTORY_COLUMNS:
                lines.append(f"- {column}")
        path.write_text("\n".join(lines), encoding="utf-8")


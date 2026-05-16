"""Chemical name and synonym standardisation agent."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import pandas as pd

from agents import safe_write_csv


class ChemicalOntologyAgent:
    """Standardise chemical names while preserving uncertainty."""

    DEFAULT_SYNONYMS: dict[str, list[str]] = {
        "PFAS": ["pfas", "perfluoro", "pfoa", "pfos", "genx"],
        "PFOA": ["pfoa", "perfluorooctanoic acid"],
        "PFOS": ["pfos", "perfluorooctanesulfonic acid"],
        "cadmium": ["cadmium", "cdcl2", " cd "],
        "lead": ["lead", " pb "],
        "mercury": ["mercury", "methylmercury", " hg "],
        "arsenic": ["arsenic", " as "],
        "pesticide": ["pesticide", "insecticide", "herbicide", "fungicide"],
        "TCDD / dioxin": ["tcdd", "dioxin", "2,3,7,8-tetrachlorodibenzo-p-dioxin"],
        "bisphenol A": ["bisphenol a", " bpa "],
        "estradiol": ["estradiol", " e2 "],
    }

    CATEGORY_MAP: dict[str, str] = {
        "PFAS": "PFAS",
        "PFOA": "PFAS",
        "PFOS": "PFAS",
        "cadmium": "heavy metal",
        "lead": "heavy metal",
        "mercury": "heavy metal",
        "arsenic": "heavy metal/metalloid",
        "pesticide": "pesticide class",
        "TCDD / dioxin": "dioxin / AHR agonist",
        "bisphenol A": "endocrine disruptor",
        "estradiol": "endocrine-active compound",
    }

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self.synonyms = self._load_synonyms(config)

    def run(self, metadata_df: pd.DataFrame) -> pd.DataFrame:
        """Add chemical ontology columns and write outputs."""
        mapped = metadata_df.copy()
        if not mapped.empty:
            standardised = mapped.apply(
                lambda row: self.standardise_chemical_name(
                    row.get("chemical_or_stressor", ""),
                    evidence_text=" ".join(
                        str(row.get(field, ""))
                        for field in ["chemical_or_stressor", "evidence_notes", "limitations"]
                    ),
                ),
                axis=1,
            )
            standardised_df = pd.DataFrame(list(standardised))
            mapped = pd.concat([mapped.reset_index(drop=True), standardised_df], axis=1)

        safe_write_csv(
            mapped,
            [
                self.project_root / "chemical_ontology_mapped.csv",
                self.project_root / "data" / "metadata" / "chemical_ontology_mapped.csv",
            ],
        )
        self._write_report(mapped)
        return mapped

    def standardise_chemical_name(
        self,
        raw_name: Any,
        evidence_text: str = "",
    ) -> dict[str, str]:
        """Return a testable standardisation result for one chemical/stressor string."""
        combined = f" {raw_name or ''} {evidence_text or ''} ".lower()
        normalised = re.sub(r"[\s_/-]+", " ", combined)

        best_match: tuple[int, str, str] | None = None
        for canonical, synonyms in self.synonyms.items():
            for synonym in synonyms:
                needle = re.sub(r"[\s_/-]+", " ", f" {synonym.lower()} ")
                if not needle.strip() or needle not in normalised:
                    continue
                synonym_text = needle.strip()
                specificity = len(synonym_text)
                if synonym_text == canonical.lower():
                    specificity += 100
                if best_match is None or specificity > best_match[0]:
                    best_match = (specificity, canonical, synonym)

        if best_match is not None:
            _, canonical, synonym = best_match
            return {
                "chemical_standard_name": canonical,
                "chemical_category": self.CATEGORY_MAP.get(canonical, "chemical/stressor"),
                "chemical_synonyms_matched": synonym,
                "chemical_mapping_status": "inferred from metadata text",
                "chemical_mapping_notes": (
                    "Check source record before treating this as confirmed dose-level exposure."
                ),
            }

        raw_text = str(raw_name or "").strip()
        if not raw_text or raw_text.lower().startswith("unknown"):
            return {
                "chemical_standard_name": "Unknown",
                "chemical_category": "Unknown",
                "chemical_synonyms_matched": "",
                "chemical_mapping_status": "missing",
                "chemical_mapping_notes": "No chemical/stressor could be standardised from metadata.",
            }

        return {
            "chemical_standard_name": raw_text,
            "chemical_category": "unmapped",
            "chemical_synonyms_matched": "",
            "chemical_mapping_status": "unmapped label retained",
            "chemical_mapping_notes": "Retained original label; add synonym only after source verification.",
        }

    def _load_synonyms(self, config: dict[str, Any]) -> dict[str, list[str]]:
        configured = config.get("chemical_ontology", {}).get("synonym_groups", {})
        if not configured:
            return self.DEFAULT_SYNONYMS
        return {
            str(canonical): [str(item).lower() for item in synonyms]
            for canonical, synonyms in configured.items()
            if isinstance(synonyms, list)
        }

    def _write_report(self, mapped: pd.DataFrame) -> None:
        path = self.project_root / "reports" / "chemical_ontology_report.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Chemical Ontology Report",
            "",
            "Chemical labels are standardised from metadata text and should be confirmed from source records before dose-response analysis.",
            "",
        ]
        if mapped.empty:
            lines.append("No metadata rows available for chemical standardisation.")
        else:
            counts = mapped["chemical_standard_name"].value_counts(dropna=False).to_dict()
            lines.append("## Standardised Labels")
            lines.append("")
            for label, count in counts.items():
                lines.append(f"- {label}: {count}")
        path.write_text("\n".join(lines), encoding="utf-8")

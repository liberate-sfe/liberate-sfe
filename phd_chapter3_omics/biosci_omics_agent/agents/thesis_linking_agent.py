"""Link dataset and analysis outputs to Chapter 3 thesis aims."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from agents import safe_write_csv


class ThesisLinkingAgent:
    """Map candidate datasets to research questions and thesis aims."""

    DEFAULT_AIMS = {
        "RQ1": "Which public omics datasets capture chemical-induced transcriptomic perturbation?",
        "RQ2": "How do responses differ across bulk, single-cell, and spatial resolutions?",
        "RQ3": "Which pathway or phenotype signals support ecotoxicology interpretation?",
        "RQ4": "Which datasets can support future transfer to Daphnia magna?",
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

    def run(self, ranked_df: pd.DataFrame) -> pd.DataFrame:
        """Write a thesis-linking matrix for ranked datasets."""
        matrix_df = pd.DataFrame([self.link_record(row) for _, row in ranked_df.iterrows()])
        safe_write_csv(
            matrix_df,
            [
                self.project_root / "thesis_linking_matrix.csv",
                self.project_root / "data" / "metadata" / "thesis_linking_matrix.csv",
            ],
        )
        self._write_report(matrix_df)
        return matrix_df

    def link_record(self, row: pd.Series | dict[str, Any]) -> dict[str, Any]:
        """Return a testable thesis-linking row for one dataset."""
        get = row.get
        text = " ".join(str(value) for value in dict(row).values()).lower()
        data_type = str(get("data_type", "")).lower()
        linked_questions = ["RQ1"]
        if any(token in data_type for token in ["bulk", "microarray", "single-cell", "spatial"]):
            linked_questions.append("RQ2")
        if any(token in text for token in ["phenotype", "pathology", "survival", "reproduction", "development"]):
            linked_questions.append("RQ3")
        if "daphnia magna" in text or "daphnia" in str(get("relevance_to_daphnia_transfer", "")).lower():
            linked_questions.append("RQ4")

        return {
            "dataset_id": get("dataset_id", ""),
            "accession": get("accession", ""),
            "linked_research_questions": "; ".join(dict.fromkeys(linked_questions)),
            "primary_thesis_use": self._primary_use(row),
            "chapter3_fit": self._chapter3_fit(row),
            "evidence_boundary": (
                "Metadata-level link only until experimental design, files, and analysis results are confirmed."
            ),
        }

    def _primary_use(self, row: pd.Series | dict[str, Any]) -> str:
        data_type = str(row.get("data_type", "")).lower()
        if "single-cell" in data_type:
            return "Cell-type-specific chemical response comparison"
        if "spatial" in data_type:
            return "Spatial distribution of chemical response"
        if "bulk" in data_type or "microarray" in data_type:
            return "Bulk perturbation signature and pathway interpretation"
        return "Dataset screening and metadata evidence"

    def _chapter3_fit(self, row: pd.Series | dict[str, Any]) -> str:
        relevance = str(row.get("relevance_to_chapter3", "")).lower()
        if "high" in relevance:
            return "High, pending source-record confirmation"
        if "medium" in relevance:
            return "Medium, useful after curation"
        return "Unclear, keep as background unless confirmed"

    def _write_report(self, matrix_df: pd.DataFrame) -> None:
        path = self.project_root / "reports" / "thesis_linking_matrix.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Thesis Linking Matrix",
            "",
            "## Research Questions",
            "",
        ]
        for key, aim in self.DEFAULT_AIMS.items():
            lines.append(f"- {key}: {aim}")
        lines.extend(["", "## Dataset Links", ""])
        if matrix_df.empty:
            lines.append("No dataset links generated.")
        else:
            for _, row in matrix_df.head(15).iterrows():
                lines.append(
                    f"- {row.get('accession', '')}: {row.get('linked_research_questions', '')}; "
                    f"{row.get('primary_thesis_use', '')}"
                )
        path.write_text("\n".join(lines), encoding="utf-8")


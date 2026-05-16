"""Figure planning agent for Chapter 3 outputs."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from agents import safe_write_csv


class FigurePlanningAgent:
    """Suggest thesis figures from ranked datasets and available metadata."""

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
        """Write a figure-planning table and markdown report."""
        rows = []
        for _, row in ranked_df.head(10).iterrows():
            rows.extend(self.suggest_figures_for_dataset(row))
        figure_df = pd.DataFrame(rows)
        safe_write_csv(
            figure_df,
            [
                self.project_root / "figure_plan.csv",
                self.project_root / "results" / "figures" / "figure_plan.csv",
            ],
        )
        self._write_report(figure_df)
        return figure_df

    def suggest_figures_for_dataset(self, row: pd.Series | dict[str, Any]) -> list[dict[str, Any]]:
        """Return testable figure suggestions for one dataset row."""
        get = row.get
        accession = str(get("accession", "Unknown"))
        data_type = str(get("data_type", "Unknown")).lower()
        species = str(get("species", "Unknown"))
        stressor = str(get("chemical_standard_name", get("chemical_or_stressor", "Unknown")))
        exposure_phrase = stressor if "exposure" in stressor.lower() else f"{stressor} exposure"

        suggestions = [
            {
                "dataset_id": get("dataset_id", ""),
                "accession": accession,
                "figure_type": "dataset inventory heatmap",
                "chapter3_message": (
                    "Shows which datasets have controls, processed data, phenotypes, "
                    "Daphnia relevance, and missing metadata."
                ),
                "required_inputs": "curated_metadata.csv; evidence_audit.csv",
                "status": "ready after metadata curation",
            }
        ]

        if "bulk" in data_type or "microarray" in data_type:
            suggestions.append(
                {
                    "dataset_id": get("dataset_id", ""),
                    "accession": accession,
                    "figure_type": "volcano plot and top-gene heatmap",
                    "chapter3_message": (
                        f"Summarises transcriptomic perturbation in {species} after {exposure_phrase}."
                    ),
                    "required_inputs": "differential expression table; sample metadata",
                    "status": "template available; needs confirmed expression matrix",
                }
            )
        if "single-cell" in data_type:
            suggestions.append(
                {
                    "dataset_id": get("dataset_id", ""),
                    "accession": accession,
                    "figure_type": "cell-type response UMAP",
                    "chapter3_message": (
                        "Shows whether chemical response is cell-type-specific rather than bulk-average."
                    ),
                    "required_inputs": "AnnData object with cell type and condition metadata",
                    "status": "template only",
                }
            )
        if "spatial" in data_type:
            suggestions.append(
                {
                    "dataset_id": get("dataset_id", ""),
                    "accession": accession,
                    "figure_type": "spatial response map",
                    "chapter3_message": (
                        "Maps transcriptomic perturbation across tissue regions or spatial spots."
                    ),
                    "required_inputs": "spatial expression object with coordinates and condition metadata",
                    "status": "template only",
                }
            )
        if species.lower() == "daphnia magna" or "daphnia" in str(get("relevance_to_daphnia_transfer", "")).lower():
            suggestions.append(
                {
                    "dataset_id": get("dataset_id", ""),
                    "accession": accession,
                    "figure_type": "Daphnia transfer relevance panel",
                    "chapter3_message": (
                        "Connects chemical transcriptomic response to later Daphnia transfer strategy."
                    ),
                    "required_inputs": "curated metadata; orthology/pathway mapping notes",
                    "status": "planning stage",
                }
            )
        return suggestions

    def _write_report(self, figure_df: pd.DataFrame) -> None:
        path = self.project_root / "reports" / "figure_plan.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Chapter 3 Figure Plan",
            "",
            "Figure suggestions are planning outputs. They become thesis figures only after source metadata and analysis results are confirmed.",
            "",
        ]
        if figure_df.empty:
            lines.append("No figure suggestions generated because no ranked datasets were available.")
        else:
            for figure_type, group in figure_df.groupby("figure_type", sort=False):
                lines.extend([f"## {figure_type}", ""])
                for _, row in group.head(5).iterrows():
                    lines.append(
                        f"- {row.get('accession', '')}: {row.get('chapter3_message', '')} "
                        f"Status: {row.get('status', '')}."
                    )
                lines.append("")
        path.write_text("\n".join(lines), encoding="utf-8")

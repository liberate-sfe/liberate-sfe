"""Human-readable report writer agent."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd


class ReportWriterAgent:
    """Generate supervisor and thesis-planning reports from workflow outputs."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def run(
        self,
        curated_df: pd.DataFrame,
        ranked_df: pd.DataFrame,
        daphnia_df: pd.DataFrame,
    ) -> None:
        """Write all standard reports."""
        reports_dir = self.project_root / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        self._write_supervisor_update(reports_dir / "supervisor_update.md", curated_df, ranked_df, daphnia_df)
        self._write_dataset_review(reports_dir / "chapter3_dataset_review.md", curated_df, ranked_df)
        self._write_analysis_plan(reports_dir / "chapter3_analysis_plan.md", ranked_df)

    def _write_supervisor_update(
        self,
        path: Path,
        curated_df: pd.DataFrame,
        ranked_df: pd.DataFrame,
        daphnia_df: pd.DataFrame,
    ) -> None:
        generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        top = ranked_df.head(5) if not ranked_df.empty else ranked_df
        lines = [
            "# Supervisor Update",
            "",
            f"Generated: {generated}",
            "",
            "## Confirmed From This Run",
            "",
            f"- Public metadata records captured: {len(curated_df)}",
            f"- Daphnia-focused metadata records captured: {len(daphnia_df)}",
            "- Large raw sequencing downloads were not run.",
            "- Unsupported live sources were converted into prepared follow-up search URLs.",
            "",
            "## Top Dataset Candidates",
            "",
        ]
        if top.empty:
            lines.append("No ranked dataset candidates were produced in this run.")
        else:
            for _, row in top.iterrows():
                lines.append(
                    f"- Rank {row.get('rank', '')}: {row.get('accession', '')} "
                    f"({row.get('database', '')}); score {row.get('ranking_score', '')}; "
                    f"{row.get('ranking_rationale', '')}"
                )
        lines.extend(
            [
                "",
                "## Assumptions Requiring Manual Confirmation",
                "",
                "- Dose and exposure duration are usually not complete in search summaries.",
                "- Processed matrix availability must be checked from each source record or file list.",
                "- Control/treatment labels should be confirmed before analysis.",
                "- AOP interpretation must be evidence-linked and should not be inferred from accession title alone.",
                "",
                "## Immediate Next Steps",
                "",
                "1. Open the source records for the top ranked datasets.",
                "2. Confirm control/treatment design, dose, duration, sample count, and tissue/cell type.",
                "3. Prefer a dataset with a processed expression matrix for the first reproducible analysis.",
                "4. Update `curated_metadata.csv` with confirmed fields before differential expression.",
            ]
        )
        path.write_text("\n".join(lines), encoding="utf-8")

    def _write_dataset_review(
        self,
        path: Path,
        curated_df: pd.DataFrame,
        ranked_df: pd.DataFrame,
    ) -> None:
        modality_counts = (
            curated_df["data_type"].value_counts().to_dict() if not curated_df.empty else {}
        )
        lines = [
            "# Chapter 3 Dataset Review",
            "",
            "## Scope",
            "",
            "This review covers public metadata candidates for chemical-induced transcriptomic responses across bulk, single-cell, spatial, and related omics resolutions.",
            "",
            "## Dataset Counts by Modality",
            "",
        ]
        if modality_counts:
            for modality, count in modality_counts.items():
                lines.append(f"- {modality}: {count}")
        else:
            lines.append("- No modalities captured.")
        lines.extend(["", "## Ranked Candidates", ""])
        if ranked_df.empty:
            lines.append("No ranked candidates available.")
        else:
            for _, row in ranked_df.head(10).iterrows():
                lines.append(
                    f"- {row.get('rank', '')}. {row.get('accession', '')} "
                    f"({row.get('database', '')}, {row.get('species', '')}, "
                    f"{row.get('data_type', '')})"
                )
        lines.extend(
            [
                "",
                "## Evidence Boundary",
                "",
                "Rows are metadata-search candidates. They become thesis-ready only after manual confirmation of experimental design, file availability, and biological context.",
            ]
        )
        path.write_text("\n".join(lines), encoding="utf-8")

    def _write_analysis_plan(self, path: Path, ranked_df: pd.DataFrame) -> None:
        first = ranked_df.iloc[0] if not ranked_df.empty else None
        lines = [
            "# Chapter 3 Analysis Plan",
            "",
            "## Aim",
            "",
            "Map chemical-induced transcriptomic responses across resolutions and evaluate how those signatures may support predictive ecotoxicology and later transfer to *Daphnia magna*.",
            "",
            "## First Analysis Candidate",
            "",
        ]
        if first is None:
            lines.append("No candidate selected yet; rerun discovery or inspect prepared repository search URLs.")
        else:
            lines.extend(
                [
                    f"- Accession: {first.get('accession', '')}",
                    f"- Database: {first.get('database', '')}",
                    f"- Species: {first.get('species', '')}",
                    f"- Data type: {first.get('data_type', '')}",
                    f"- Source: {first.get('source_link', '')}",
                ]
            )
        lines.extend(
            [
                "",
                "## Analysis Sequence",
                "",
                "1. Confirm metadata and processed expression availability.",
                "2. Build a small reproducible preprocessing script for one dataset.",
                "3. Run modality-appropriate differential expression.",
                "4. Summarise pathway-level effects and toxicology relevance.",
                "5. Compare candidate signatures across species or resolutions only after within-dataset analysis is stable.",
                "",
                "## Guardrails",
                "",
                "- Do not download large raw data without explicit approval.",
                "- Do not fabricate AOP links or dataset accessions.",
                "- Keep every dataset traceable to a source URL and accession.",
            ]
        )
        path.write_text("\n".join(lines), encoding="utf-8")


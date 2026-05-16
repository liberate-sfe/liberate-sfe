"""Concise weekly update generator for supervisors."""

from __future__ import annotations

import logging
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd


class SupervisorReportAgent:
    """Generate a short weekly update for Albert / Luisa."""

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
        metadata_df: pd.DataFrame,
        ranked_df: pd.DataFrame,
        audit_df: pd.DataFrame,
        chemical_df: pd.DataFrame,
    ) -> str:
        """Write and return the weekly supervisor update text."""
        report = self.build_weekly_update(metadata_df, ranked_df, audit_df, chemical_df)
        path = self.project_root / "reports" / "weekly_supervisor_update.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(report, encoding="utf-8")
        return report

    def build_weekly_update(
        self,
        metadata_df: pd.DataFrame,
        ranked_df: pd.DataFrame,
        audit_df: pd.DataFrame,
        chemical_df: pd.DataFrame,
    ) -> str:
        """Return a concise, testable weekly update markdown string."""
        top = ranked_df.head(3) if not ranked_df.empty else ranked_df
        audit_needs_review = (
            int((audit_df["audit_status"] == "Needs review").sum())
            if "audit_status" in audit_df.columns
            else 0
        )
        chemical_labels = (
            chemical_df["chemical_standard_name"].value_counts().head(5).to_dict()
            if "chemical_standard_name" in chemical_df.columns
            else {}
        )
        lines = [
            "# Weekly Supervisor Update",
            "",
            f"Date: {date.today().isoformat()}",
            "Audience: Albert / Luisa",
            "",
            "## Progress This Week",
            "",
            "- Built metadata-first discovery workflow for Chapter 3 dataset screening.",
            f"- Captured {len(metadata_df)} public metadata records and ranked {len(ranked_df)} candidates.",
            "- Added chemical-name standardisation and evidence audit checks.",
            "- Large raw sequencing downloads remain disabled.",
            "",
            "## Current Best Candidates",
            "",
        ]
        if top.empty:
            lines.append("- No ranked candidates yet; next step is to inspect prepared repository search URLs.")
        else:
            for _, row in top.iterrows():
                lines.append(
                    f"- {row.get('rank', '')}. {row.get('accession', '')} "
                    f"({row.get('database', '')}, {row.get('species', '')}, "
                    f"{row.get('data_type', '')}); score {row.get('ranking_score', '')}"
                )
        lines.extend(["", "## Chemical/Stressor Labels Found", ""])
        if chemical_labels:
            for label, count in chemical_labels.items():
                lines.append(f"- {label}: {count}")
        else:
            lines.append("- No standardised chemical labels yet.")
        lines.extend(
            [
                "",
                "## Evidence and Metadata Gaps",
                "",
                f"- Rows needing audit review: {audit_needs_review}",
                "- Dose, duration, tissue/cell type, controls, and paper links require manual confirmation before analysis.",
                "",
                "## Proposed Next Step",
                "",
                "Open the top-ranked source records, confirm processed expression matrices and control/treatment design, then select one dataset for a small reproducible preprocessing and differential-expression demo.",
            ]
        )
        return "\n".join(lines)


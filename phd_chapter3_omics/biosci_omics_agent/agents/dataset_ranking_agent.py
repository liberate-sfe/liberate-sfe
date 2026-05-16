"""Dataset ranking agent for Chapter 3 feasibility."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import pandas as pd

from agents import ensure_inventory_columns, safe_write_csv, yes_no_unknown


class DatasetRankingAgent:
    """Rank datasets by usefulness for the Chapter 3 first milestone."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self.top_n = int(config.get("ranking", {}).get("top_n", 10))

    def run(self, curated_df: pd.DataFrame) -> pd.DataFrame:
        """Score, rank, and save top datasets."""
        ranked = ensure_inventory_columns(curated_df)
        if not ranked.empty:
            ranked = ranked.copy()
            ranked["ranking_score"] = ranked.apply(self._score_row, axis=1)
            ranked["ranking_rationale"] = ranked.apply(self._rationale, axis=1)
            ranked = ranked.sort_values(
                by=["ranking_score", "metadata_quality_score"],
                ascending=[False, False],
            ).reset_index(drop=True)
            ranked["rank"] = ranked.index + 1

        top = ranked.head(self.top_n) if not ranked.empty else ranked
        safe_write_csv(
            top,
            [
                self.project_root / "top_10_datasets.csv",
                self.project_root / "data" / "inventory" / "top_10_datasets.csv",
            ],
        )
        self._write_shortlist(top)
        self._write_recommended_first_analysis(top)
        return ranked

    def _score_row(self, row: pd.Series) -> float:
        score = 0.0
        text = self._row_text(row)
        if any(token in text for token in ["chemical", "toxic", "pesticide", "pfas", "metal", "dioxin"]):
            score += 3
        if yes_no_unknown(row.get("control_available")) == "Yes":
            score += 2
        if self._has_numeric_sample_size(row.get("sample_size")):
            score += 1
        if yes_no_unknown(row.get("processed_data_available")) == "Yes":
            score += 2
        elif yes_no_unknown(row.get("processed_data_available")) == "Unknown":
            score += 0.5
        if str(row.get("species", "")).lower() == "daphnia magna":
            score += 2
        elif any(token in text for token in ["danio rerio", "zebrafish", "rat", "mouse", "human"]):
            score += 1
        data_type = str(row.get("data_type", "")).lower()
        if any(token in data_type for token in ["bulk", "microarray", "single-cell", "spatial"]):
            score += 2
        if "high" in str(row.get("relevance_to_chapter3", "")).lower():
            score += 2
        if "high" in str(row.get("relevance_to_daphnia_transfer", "")).lower():
            score += 2
        if yes_no_unknown(row.get("phenotype_available")) == "Yes":
            score += 1
        metadata_score = row.get("metadata_quality_score", 0)
        try:
            score += min(float(metadata_score), 12.0) / 4.0
        except (TypeError, ValueError):
            pass
        return round(score, 2)

    def _rationale(self, row: pd.Series) -> str:
        reasons: list[str] = []
        if "high" in str(row.get("relevance_to_chapter3", "")).lower():
            reasons.append("high Chapter 3 relevance")
        if str(row.get("species", "")).lower() == "daphnia magna":
            reasons.append("direct Daphnia relevance")
        if yes_no_unknown(row.get("control_available")) == "Yes":
            reasons.append("control evidence in metadata")
        if yes_no_unknown(row.get("phenotype_available")) == "Yes":
            reasons.append("phenotype terms present")
        if not reasons:
            reasons.append("candidate requires manual verification")
        return "; ".join(reasons)

    def _row_text(self, row: pd.Series) -> str:
        return " ".join(str(value) for value in row.to_dict().values()).lower()

    def _has_numeric_sample_size(self, value: Any) -> bool:
        return bool(re.search(r"\d", str(value or "")))

    def _write_shortlist(self, top: pd.DataFrame) -> None:
        path = self.project_root / "dataset_shortlist.md"
        lines = [
            "# Dataset Shortlist for Chapter 3",
            "",
            "Generated from traceable public metadata rows. Ranking is a screening aid, not a final dataset decision.",
            "",
        ]
        if top.empty:
            lines.append("No datasets were ranked in this run.")
        else:
            for _, row in top.iterrows():
                lines.extend(
                    [
                        f"## Rank {row.get('rank', '')}: {row.get('accession', 'Unknown accession')} ({row.get('database', 'Unknown database')})",
                        "",
                        f"- Score: {row.get('ranking_score', '')}",
                        f"- Species: {row.get('species', 'Unknown')}",
                        f"- Data type: {row.get('data_type', 'Unknown')}",
                        f"- Stressor: {row.get('chemical_or_stressor', 'Unknown')}",
                        f"- Control available: {row.get('control_available', 'Unknown')}",
                        f"- Processed data available: {row.get('processed_data_available', 'Unknown')}",
                        f"- Rationale: {row.get('ranking_rationale', '')}",
                        f"- Source: {row.get('source_link', '')}",
                        "",
                    ]
                )
        path.write_text("\n".join(lines), encoding="utf-8")

    def _write_recommended_first_analysis(self, top: pd.DataFrame) -> None:
        path = self.project_root / "recommended_first_analysis.md"
        lines = [
            "# Recommended First Analysis",
            "",
            "Use the top-ranked dataset only after opening the source record and confirming controls, dose, duration, sample metadata, and processed expression files.",
            "",
        ]
        if top.empty:
            lines.append("No recommendation can be made because no datasets were ranked.")
        else:
            first = top.iloc[0]
            lines.extend(
                [
                    f"Recommended first candidate: **{first.get('accession', 'Unknown')}** from **{first.get('database', 'Unknown')}**.",
                    "",
                    "Why this is a reasonable first screen:",
                    "",
                    f"- {first.get('ranking_rationale', 'Ranking rationale unavailable')}",
                    f"- Data type: {first.get('data_type', 'Unknown')}",
                    f"- Species: {first.get('species', 'Unknown')}",
                    "",
                    "Immediate validation steps:",
                    "",
                    "1. Open the source record and confirm that the accession matches the intended study.",
                    "2. Confirm that control and treatment samples are clearly labelled.",
                    "3. Prefer processed expression matrices or count tables before considering raw data.",
                    "4. Record dose, duration, tissue, and phenotype fields in `curated_metadata.csv`.",
                ]
            )
        path.write_text("\n".join(lines), encoding="utf-8")


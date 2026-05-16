"""Daphnia-focused discovery and inventory agent."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from agents import ensure_inventory_columns, safe_write_csv
from agents.dataset_discovery_agent import DatasetDiscoveryAgent


class DaphniaDataHarvesterAgent:
    """Collect and classify Daphnia magna public omics metadata."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        search_terms: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.search_terms = search_terms
        self.logger = logger or logging.getLogger(__name__)

    def run(self, discovery_agent: DatasetDiscoveryAgent) -> pd.DataFrame:
        """Run Daphnia-specific searches and save inventory plus shortlist."""
        terms = self.search_terms.get("daphnia_terms", [])
        daphnia_df, query_log_df = discovery_agent.discover_terms(
            terms=terms,
            context_label="daphnia",
            id_prefix="DPH",
        )
        if not daphnia_df.empty:
            daphnia_df = ensure_inventory_columns(daphnia_df)
            daphnia_df["daphnia_study_context"] = daphnia_df.apply(
                lambda row: self._classify_context(row), axis=1
            )
            daphnia_df["daphnia_priority"] = daphnia_df.apply(
                lambda row: self._priority(row), axis=1
            )
            daphnia_df["transfer_learning_use"] = daphnia_df.apply(
                lambda row: self._transfer_use(row), axis=1
            )

        safe_write_csv(
            daphnia_df,
            [
                self.project_root / "daphnia_inventory.csv",
                self.project_root / "data" / "inventory" / "daphnia_inventory.csv",
            ],
        )
        query_path = self.project_root / "data" / "inventory" / "daphnia_repository_search_queries.csv"
        query_path.parent.mkdir(parents=True, exist_ok=True)
        query_log_df.to_csv(query_path, index=False)
        self._write_shortlist(daphnia_df)
        return daphnia_df

    def _classify_context(self, row: pd.Series) -> str:
        text = self._row_text(row)
        if any(token in text for token in ["pesticide", "chemical", "toxic", "metal", "pfas", "dioxin"]):
            return "chemical exposure"
        if any(token in text for token in ["temperature", "salinity", "hypoxia", "environmental stress"]):
            return "environmental stress"
        if any(token in text for token in ["infection", "pathogen", "parasite"]):
            return "infection"
        if any(token in text for token in ["development", "embryo", "life stage"]):
            return "development"
        return "general reference or unclear"

    def _priority(self, row: pd.Series) -> str:
        context = str(row.get("daphnia_study_context", "")).lower()
        relevance = str(row.get("relevance_to_chapter3", "")).lower()
        if "chemical exposure" in context and "high" in relevance:
            return "High"
        if "chemical exposure" in context:
            return "Medium"
        return "Lower for first Chapter 3 analysis"

    def _transfer_use(self, row: pd.Series) -> str:
        context = str(row.get("daphnia_study_context", "")).lower()
        if "chemical exposure" in context:
            return "Direct Daphnia chemical-response candidate; verify dose and controls."
        if "development" in context or "reference" in context:
            return "Background annotation or baseline-expression reference."
        return "Potential contextual dataset after metadata verification."

    def _row_text(self, row: pd.Series) -> str:
        fields = [
            "species",
            "data_type",
            "chemical_or_stressor",
            "limitations",
            "evidence_notes",
        ]
        return " ".join(str(row.get(field, "")) for field in fields).lower()

    def _write_shortlist(self, daphnia_df: pd.DataFrame) -> None:
        path = self.project_root / "daphnia_shortlist.md"
        lines = [
            "# Daphnia Magna Dataset Shortlist",
            "",
            "This shortlist is generated from public metadata search results only. Confirm dose, duration, controls, and file availability from the source record before analysis.",
            "",
        ]
        if daphnia_df.empty:
            lines.extend(
                [
                    "No Daphnia records were returned by the live APIs in this run.",
                    "",
                    "Use `data/inventory/daphnia_repository_search_queries.csv` for manual follow-up.",
                ]
            )
        else:
            ordered = daphnia_df.sort_values(
                by=["daphnia_priority", "relevance_to_chapter3"],
                ascending=[True, True],
            )
            for _, row in ordered.head(10).iterrows():
                lines.extend(
                    [
                        f"## {row.get('accession', 'Unknown accession')} ({row.get('database', 'Unknown database')})",
                        "",
                        f"- Species: {row.get('species', 'Unknown')}",
                        f"- Data type: {row.get('data_type', 'Unknown')}",
                        f"- Context: {row.get('daphnia_study_context', 'Unknown')}",
                        f"- Priority: {row.get('daphnia_priority', 'Unknown')}",
                        f"- Transfer use: {row.get('transfer_learning_use', 'Unknown')}",
                        f"- Source: {row.get('source_link', '')}",
                        f"- Evidence: {row.get('evidence_notes', '')}",
                        "",
                    ]
                )
        path.write_text("\n".join(lines), encoding="utf-8")


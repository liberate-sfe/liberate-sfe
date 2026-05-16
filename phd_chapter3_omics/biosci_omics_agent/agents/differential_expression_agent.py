"""Differential-expression template agent."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any


class DifferentialExpressionAgent:
    """Create result directories for chemical perturbation signature analyses."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def run(self) -> None:
        """Ensure standard DE output locations exist."""
        output_dir = self.project_root / "results" / "differential_expression"
        output_dir.mkdir(parents=True, exist_ok=True)
        readme = output_dir / "README.md"
        readme.write_text(
            "\n".join(
                [
                    "# Differential Expression Results",
                    "",
                    "Expected standard result columns:",
                    "",
                    "- dataset_id",
                    "- accession",
                    "- contrast",
                    "- gene_id",
                    "- gene_symbol",
                    "- log2_fold_change",
                    "- statistic",
                    "- p_value",
                    "- adjusted_p_value",
                    "- method",
                    "",
                    "Use the modality-specific scripts in `scripts/` as starting templates.",
                ]
            ),
            encoding="utf-8",
        )


"""Preprocessing scaffold agent for small reproducible examples."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd


class OmicsPreprocessingAgent:
    """Prepare reusable preprocessing folders, examples, and QC placeholders."""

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
        """Create small example data and a QC report template."""
        processed_dir = self.project_root / "data" / "processed"
        qc_dir = self.project_root / "qc_reports"
        processed_dir.mkdir(parents=True, exist_ok=True)
        qc_dir.mkdir(parents=True, exist_ok=True)

        example_path = processed_dir / "example_expression_matrix.csv"
        if not example_path.exists():
            example = pd.DataFrame(
                {
                    "gene_id": ["gene_A", "gene_B", "gene_C", "gene_D"],
                    "control_1": [100, 50, 20, 8],
                    "control_2": [98, 48, 22, 9],
                    "treated_1": [145, 40, 21, 30],
                    "treated_2": [151, 38, 23, 28],
                }
            )
            example.to_csv(example_path, index=False)

        report_path = qc_dir / "example_qc_report.md"
        report_path.write_text(
            "\n".join(
                [
                    "# Example QC Report",
                    "",
                    "This is a small synthetic expression matrix used only to test scripts and notebook structure.",
                    "",
                    "Minimum checks for real datasets:",
                    "",
                    "- Confirm sample labels match source metadata.",
                    "- Confirm control and treatment groups.",
                    "- Check missing values and duplicate gene identifiers.",
                    "- Select normalisation appropriate to the modality.",
                    "- Record every filtering decision in a reproducible script.",
                ]
            ),
            encoding="utf-8",
        )


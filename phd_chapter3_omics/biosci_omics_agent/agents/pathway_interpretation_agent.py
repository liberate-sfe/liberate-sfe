"""Pathway and toxicology interpretation template agent."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any


class PathwayInterpretationAgent:
    """Prepare pathway-analysis outputs and interpretation templates."""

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
        """Create pathway result directory and template markdown."""
        output_dir = self.project_root / "results" / "pathway_analysis"
        output_dir.mkdir(parents=True, exist_ok=True)
        template_path = self.project_root / "pathway_interpretation_template.md"
        template_path.write_text(
            "\n".join(
                [
                    "# Pathway Interpretation Template",
                    "",
                    "## Dataset and Contrast",
                    "",
                    "- Dataset accession:",
                    "- Species:",
                    "- Tissue/cell type:",
                    "- Chemical/stressor:",
                    "- Dose and duration:",
                    "- Control definition:",
                    "",
                    "## Gene-Level Evidence",
                    "",
                    "- Differential-expression method:",
                    "- Multiple-testing correction:",
                    "- Number of significant genes:",
                    "- Directional signature summary:",
                    "",
                    "## Pathway Evidence",
                    "",
                    "- GO terms:",
                    "- KEGG pathways:",
                    "- Reactome pathways:",
                    "- Toxicology-relevant pathways:",
                    "",
                    "## AOP-Related Notes",
                    "",
                    "Record only evidence-supported links. Do not fabricate molecular initiating events, key events, or adverse outcomes.",
                    "",
                    "## Thesis-Relevant Interpretation",
                    "",
                    "- What biological response is supported by the data?",
                    "- What is uncertain because of metadata, species, or platform limitations?",
                    "- How does this help map chemical-induced transcriptomic responses across resolutions?",
                ]
            ),
            encoding="utf-8",
        )


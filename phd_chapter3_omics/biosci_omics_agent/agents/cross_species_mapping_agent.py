"""Cross-species mapping plan agent."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any


class CrossSpeciesMappingAgent:
    """Prepare a conservative Daphnia transfer strategy."""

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
        """Write a cross-species mapping plan."""
        plan_path = self.project_root / "cross_species_mapping_plan.md"
        plan_path.write_text(
            "\n".join(
                [
                    "# Cross-Species Mapping Plan",
                    "",
                    "Goal: support later transfer from data-rich organisms to *Daphnia magna* without overclaiming direct gene conservation.",
                    "",
                    "## Strategy",
                    "",
                    "1. Start with source species that have strong annotation and toxicogenomics depth, such as human, mouse, rat, and zebrafish.",
                    "2. Map genes to stable identifiers before orthology lookup.",
                    "3. Use direct orthologs where supported by a documented database.",
                    "4. Prefer pathway-level comparison when one-to-one orthology is weak or missing.",
                    "5. Record unmapped genes and ambiguous many-to-many mappings.",
                    "",
                    "## Daphnia-Specific Constraints",
                    "",
                    "- Annotation depth is lower than for mammalian model organisms.",
                    "- Some toxicology pathways may be conserved at process level but not gene-symbol level.",
                    "- Pathway databases may not cover *Daphnia magna* directly.",
                    "",
                    "## Evidence Rules",
                    "",
                    "- Keep database name, version/date, and query parameters for every mapping.",
                    "- Separate direct ortholog evidence from pathway-level inference.",
                    "- Do not treat missing annotation as absence of biology.",
                ]
            ),
            encoding="utf-8",
        )


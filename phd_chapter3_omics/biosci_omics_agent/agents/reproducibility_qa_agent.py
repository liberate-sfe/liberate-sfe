"""Reproducibility and QA checks."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import pandas as pd

from agents import INVENTORY_COLUMNS


class ReproducibilityAndQAAgent:
    """Run lightweight checks for schema, traceability, and project hygiene."""

    ACCESSION_PATTERN = re.compile(
        r"^(GSE|GDS|GPL|SRP|SRA|SRR|SRX|PRJNA|E-|S-)[A-Z0-9-]*\d+",
        re.IGNORECASE,
    )

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def run(self, inventory_df: pd.DataFrame) -> list[str]:
        """Run QA checks and save a report."""
        issues: list[str] = []
        issues.extend(self._check_required_files())
        issues.extend(self._check_inventory(inventory_df))
        self._write_report(issues)
        self._write_log(issues)
        return issues

    def _check_required_files(self) -> list[str]:
        required = [
            "README.md",
            "requirements.txt",
            "config/workflow_config.yaml",
            "config/search_terms.yaml",
            "config/data_sources.yaml",
            "config/thesis_plan.yaml",
            "config/open_dataset_seeds.yaml",
            "agents/chemical_ontology_agent.py",
            "agents/evidence_audit_agent.py",
            "agents/supervisor_report_agent.py",
            "agents/figure_planning_agent.py",
            "agents/thesis_linking_agent.py",
            "agents/risk_limitation_agent.py",
            "agents/open_dataset_landscape_agent.py",
            "scripts/run_workflow.py",
            "scripts/build_grs3_dataset_landscape.py",
            "scripts/download_processed_data.py",
            "scripts/download_raw_data_PLACEHOLDER.sh",
            "reports/source_file_audit.md",
        ]
        missing = []
        for relative in required:
            if not (self.project_root / relative).exists():
                missing.append(f"Missing required file: {relative}")
        return missing

    def _check_inventory(self, inventory_df: pd.DataFrame) -> list[str]:
        issues: list[str] = []
        missing_columns = [column for column in INVENTORY_COLUMNS if column not in inventory_df.columns]
        if missing_columns:
            issues.append("Inventory missing columns: " + ", ".join(missing_columns))
        if inventory_df.empty:
            issues.append("Inventory is empty; inspect API/network availability and prepared search URLs.")
            return issues
        for _, row in inventory_df.iterrows():
            accession = str(row.get("accession", "")).strip()
            if not accession:
                issues.append(f"{row.get('dataset_id', '<no id>')}: missing accession")
            elif not self.ACCESSION_PATTERN.match(accession):
                issues.append(
                    f"{row.get('dataset_id', accession)}: accession pattern needs manual verification ({accession})"
                )
            if not str(row.get("source_link", "")).strip():
                issues.append(f"{row.get('dataset_id', accession)}: missing source_link")
            if not str(row.get("evidence_notes", "")).strip():
                issues.append(f"{row.get('dataset_id', accession)}: missing evidence_notes")
        return issues

    def _write_report(self, issues: list[str]) -> None:
        report_path = self.project_root / "reports" / "qa_report.md"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Reproducibility and QA Report",
            "",
            "## Checks",
            "",
            "- Required project files",
            "- Inventory schema",
            "- Accession-like identifiers",
            "- Source links",
            "- Evidence notes",
            "",
            "## Issues",
            "",
        ]
        if issues:
            lines.extend(f"- {issue}" for issue in issues)
        else:
            lines.append("- No issues found by lightweight QA checks.")
        report_path.write_text("\n".join(lines), encoding="utf-8")

    def _write_log(self, issues: list[str]) -> None:
        log_path = self.project_root / "logs" / "qa_checks.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        if issues:
            log_path.write_text("\n".join(issues), encoding="utf-8")
        else:
            log_path.write_text("No QA issues found.\n", encoding="utf-8")

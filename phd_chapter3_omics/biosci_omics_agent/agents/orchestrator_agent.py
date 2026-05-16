"""Workflow orchestrator for the Biosciences omics research-agent system."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from agents.chemical_ontology_agent import ChemicalOntologyAgent
from agents.cross_species_mapping_agent import CrossSpeciesMappingAgent
from agents.data_access_agent import DataAccessAgent
from agents.daphnia_data_harvester_agent import DaphniaDataHarvesterAgent
from agents.dataset_discovery_agent import DatasetDiscoveryAgent
from agents.dataset_ranking_agent import DatasetRankingAgent
from agents.differential_expression_agent import DifferentialExpressionAgent
from agents.evidence_audit_agent import EvidenceAuditAgent
from agents.figure_planning_agent import FigurePlanningAgent
from agents.metadata_curation_agent import MetadataCurationAgent
from agents.omics_preprocessing_agent import OmicsPreprocessingAgent
from agents.pathway_interpretation_agent import PathwayInterpretationAgent
from agents.report_writer_agent import ReportWriterAgent
from agents.reproducibility_qa_agent import ReproducibilityAndQAAgent
from agents.risk_limitation_agent import RiskAndLimitationAgent
from agents.supervisor_report_agent import SupervisorReportAgent
from agents.thesis_linking_agent import ThesisLinkingAgent


class OrchestratorAgent:
    """Coordinate all research-agent workflow steps."""

    def __init__(
        self,
        project_root: Path,
        config_path: Path | None = None,
    ) -> None:
        self.project_root = project_root
        self.config_path = config_path or project_root / "config" / "workflow_config.yaml"
        self.config = self.load_structured_file(self.config_path)
        self.search_terms = self.load_structured_file(project_root / "config" / "search_terms.yaml")
        self.data_sources = self.load_structured_file(project_root / "config" / "data_sources.yaml")
        self.logger = self._setup_logging()

    @staticmethod
    def load_structured_file(path: Path) -> dict[str, Any]:
        """Load JSON-compatible YAML, with PyYAML support if installed."""
        text = path.read_text(encoding="utf-8")
        try:
            import yaml  # type: ignore

            loaded = yaml.safe_load(text)
            return loaded or {}
        except ModuleNotFoundError:
            return json.loads(text)
        except Exception:
            return json.loads(text)

    def run(self, max_results_override: int | None = None) -> dict[str, Any]:
        """Execute the metadata-first workflow."""
        if max_results_override is not None:
            self.config.setdefault("discovery", {})[
                "max_results_per_term_per_source"
            ] = max_results_override

        self._ensure_directories()
        self.logger.info("Starting Biosciences omics workflow")
        if not self.config.get("allow_large_downloads", False):
            self.logger.info("Large raw-data downloads are disabled")

        discovery_agent = DatasetDiscoveryAgent(
            self.project_root, self.config, self.search_terms, self.data_sources, self.logger
        )
        inventory_df = discovery_agent.run()
        self.logger.info("Discovery records: %s", len(inventory_df))

        daphnia_df = DaphniaDataHarvesterAgent(
            self.project_root, self.config, self.search_terms, self.logger
        ).run(discovery_agent)
        self.logger.info("Daphnia records: %s", len(daphnia_df))

        data_access_agent = DataAccessAgent(self.project_root, self.config, self.logger)
        manifest_df = data_access_agent.run(inventory_df)
        inventory_for_curation = (
            data_access_agent.annotated_inventory
            if data_access_agent.annotated_inventory is not None
            else inventory_df
        )
        curated_df = MetadataCurationAgent(self.project_root, self.config, self.logger).run(
            inventory_for_curation
        )
        chemical_df = ChemicalOntologyAgent(self.project_root, self.config, self.logger).run(
            curated_df
        )
        evidence_audit_df = EvidenceAuditAgent(self.project_root, self.config, self.logger).run(
            chemical_df
        )

        OmicsPreprocessingAgent(self.project_root, self.config, self.logger).run()
        DifferentialExpressionAgent(self.project_root, self.config, self.logger).run()
        PathwayInterpretationAgent(self.project_root, self.config, self.logger).run()
        CrossSpeciesMappingAgent(self.project_root, self.config, self.logger).run()

        ranked_df = DatasetRankingAgent(self.project_root, self.config, self.logger).run(chemical_df)
        figure_df = FigurePlanningAgent(self.project_root, self.config, self.logger).run(ranked_df)
        thesis_linking_df = ThesisLinkingAgent(self.project_root, self.config, self.logger).run(
            ranked_df
        )
        risk_df = RiskAndLimitationAgent(self.project_root, self.config, self.logger).run(
            chemical_df, evidence_audit_df
        )
        ReportWriterAgent(self.project_root, self.config, self.logger).run(
            chemical_df, ranked_df, daphnia_df
        )
        SupervisorReportAgent(self.project_root, self.config, self.logger).run(
            chemical_df, ranked_df, evidence_audit_df, chemical_df
        )
        qa_issues = ReproducibilityAndQAAgent(self.project_root, self.config, self.logger).run(
            chemical_df
        )

        summary = {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "inventory_records": int(len(inventory_df)),
            "daphnia_records": int(len(daphnia_df)),
            "download_manifest_records": int(len(manifest_df)),
            "chemical_ontology_records": int(len(chemical_df)),
            "evidence_audit_records": int(len(evidence_audit_df)),
            "ranked_records": int(len(ranked_df)),
            "figure_suggestions": int(len(figure_df)),
            "thesis_links": int(len(thesis_linking_df)),
            "risk_records": int(len(risk_df)),
            "qa_issue_count": int(len(qa_issues)),
            "large_downloads_allowed": bool(self.config.get("allow_large_downloads", False)),
        }
        self._write_final_summary(summary, ranked_df, qa_issues)
        self.logger.info("Workflow complete")
        return summary

    def _setup_logging(self) -> logging.Logger:
        logs_dir = self.project_root / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger("biosci_omics_agent")
        logger.setLevel(logging.INFO)
        logger.handlers.clear()
        formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        file_handler = logging.FileHandler(logs_dir / "workflow.log", encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
        return logger

    def _ensure_directories(self) -> None:
        directories = [
            "data/raw",
            "data/processed",
            "data/metadata",
            "data/inventory",
            "scripts",
            "notebooks",
            "results/differential_expression",
            "results/pathway_analysis",
            "results/figures",
            "reports",
            "tests",
            "logs",
            "qc_reports",
        ]
        for relative in directories:
            (self.project_root / relative).mkdir(parents=True, exist_ok=True)

    def _write_final_summary(
        self,
        summary: dict[str, Any],
        ranked_df: pd.DataFrame,
        qa_issues: list[str],
    ) -> None:
        lines = [
            "# Final Run Summary",
            "",
            f"Generated: {summary['generated_at_utc']}",
            "",
            f"- Inventory records: {summary['inventory_records']}",
            f"- Daphnia records: {summary['daphnia_records']}",
            f"- Download manifest records: {summary['download_manifest_records']}",
            f"- Chemical ontology records: {summary['chemical_ontology_records']}",
            f"- Evidence audit records: {summary['evidence_audit_records']}",
            f"- Ranked records: {summary['ranked_records']}",
            f"- Figure suggestions: {summary['figure_suggestions']}",
            f"- Thesis links: {summary['thesis_links']}",
            f"- Risk records: {summary['risk_records']}",
            f"- QA issue count: {summary['qa_issue_count']}",
            f"- Large downloads allowed: {summary['large_downloads_allowed']}",
            "",
            "## Top Ranked Records",
            "",
        ]
        if ranked_df.empty:
            lines.append("No ranked records.")
        else:
            for _, row in ranked_df.head(5).iterrows():
                lines.append(
                    f"- {row.get('rank', '')}. {row.get('accession', '')} "
                    f"({row.get('database', '')}) score {row.get('ranking_score', '')}"
                )
        lines.extend(["", "## QA Issues", ""])
        if qa_issues:
            lines.extend(f"- {issue}" for issue in qa_issues)
        else:
            lines.append("- No issues found by lightweight QA checks.")
        (self.project_root / "reports" / "final_run_summary.md").write_text(
            "\n".join(lines), encoding="utf-8"
        )

"""Tests for planning, thesis-linking, and risk agents."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.figure_planning_agent import FigurePlanningAgent  # noqa: E402
from agents.risk_limitation_agent import RiskAndLimitationAgent  # noqa: E402
from agents.thesis_linking_agent import ThesisLinkingAgent  # noqa: E402


class FigurePlanningAgentTests(unittest.TestCase):
    def test_bulk_daphnia_dataset_gets_de_and_transfer_figures(self) -> None:
        agent = FigurePlanningAgent(PROJECT_ROOT, {})
        suggestions = agent.suggest_figures_for_dataset(
            {
                "dataset_id": "TEST-1",
                "accession": "GSE12345",
                "species": "Daphnia magna",
                "data_type": "bulk RNA-seq",
                "chemical_standard_name": "cadmium",
                "relevance_to_daphnia_transfer": "High",
            }
        )
        figure_types = {item["figure_type"] for item in suggestions}
        self.assertIn("volcano plot and top-gene heatmap", figure_types)
        self.assertIn("Daphnia transfer relevance panel", figure_types)


class ThesisLinkingAgentTests(unittest.TestCase):
    def test_daphnia_phenotype_dataset_links_to_all_relevant_questions(self) -> None:
        agent = ThesisLinkingAgent(PROJECT_ROOT, {})
        link = agent.link_record(
            {
                "dataset_id": "TEST-1",
                "accession": "GSE12345",
                "species": "Daphnia magna",
                "data_type": "bulk RNA-seq",
                "phenotype_available": "Yes",
                "evidence_notes": "survival phenotype after chemical exposure",
                "relevance_to_chapter3": "High",
                "relevance_to_daphnia_transfer": "High",
            }
        )
        questions = link["linked_research_questions"]
        self.assertIn("RQ1", questions)
        self.assertIn("RQ2", questions)
        self.assertIn("RQ3", questions)
        self.assertIn("RQ4", questions)


class RiskAndLimitationAgentTests(unittest.TestCase):
    def test_missing_metadata_unknown_sample_and_no_control_is_high_risk(self) -> None:
        agent = RiskAndLimitationAgent(PROJECT_ROOT, {})
        risk = agent.assess_record(
            {
                "dataset_id": "TEST-1",
                "accession": "GSE12345",
                "species": "Daphnia magna",
                "sample_size": "Unknown",
                "processed_data_available": "Unknown",
                "control_available": "Unknown",
                "missing_metadata_fields": "exposure_dose; exposure_duration",
            },
            {"audit_issues": "paper/publication link not recorded"},
        )
        self.assertEqual(risk["risk_level"], "High")
        self.assertIn("missing metadata", risk["risks"])
        self.assertIn("Daphnia annotation uncertainty", risk["risks"])


if __name__ == "__main__":
    unittest.main()


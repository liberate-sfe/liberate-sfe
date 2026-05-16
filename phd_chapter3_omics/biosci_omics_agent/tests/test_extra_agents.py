"""Tests for the extra Chapter 3 support agents."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.chemical_ontology_agent import ChemicalOntologyAgent  # noqa: E402
from agents.evidence_audit_agent import EvidenceAuditAgent  # noqa: E402
from agents.supervisor_report_agent import SupervisorReportAgent  # noqa: E402


class ChemicalOntologyAgentTests(unittest.TestCase):
    def test_standardise_specific_pfoa_over_pfas_family(self) -> None:
        agent = ChemicalOntologyAgent(PROJECT_ROOT, {})
        result = agent.standardise_chemical_name("PFOA exposure")
        self.assertEqual(result["chemical_standard_name"], "PFOA")
        self.assertEqual(result["chemical_category"], "PFAS")

    def test_standardise_cadmium_synonym(self) -> None:
        agent = ChemicalOntologyAgent(PROJECT_ROOT, {})
        result = agent.standardise_chemical_name("CdCl2 treatment")
        self.assertEqual(result["chemical_standard_name"], "cadmium")
        self.assertEqual(result["chemical_category"], "heavy metal")


class EvidenceAuditAgentTests(unittest.TestCase):
    def test_audit_flags_missing_paper_and_metadata(self) -> None:
        agent = EvidenceAuditAgent(PROJECT_ROOT, {})
        row = {
            "dataset_id": "TEST-1",
            "database": "GEO",
            "accession": "GSE12345",
            "source_link": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE12345",
            "species": "Daphnia magna",
            "data_type": "bulk RNA-seq",
            "chemical_or_stressor": "cadmium",
            "exposure_dose": "Unknown",
            "exposure_duration": "24 h",
            "control_available": "Yes",
            "sample_size": "6",
            "tissue_or_cell_type": "whole body",
            "evidence_notes": "Test metadata row.",
        }
        audit = agent.audit_record(row)
        self.assertEqual(audit["has_valid_accession_pattern"], "Yes")
        self.assertEqual(audit["has_source_link"], "Yes")
        self.assertEqual(audit["has_paper_link"], "No")
        self.assertIn("exposure_dose", audit["missing_metadata_fields"])
        self.assertEqual(audit["audit_status"], "Needs review")


class SupervisorReportAgentTests(unittest.TestCase):
    def test_weekly_update_contains_supervisor_context(self) -> None:
        agent = SupervisorReportAgent(PROJECT_ROOT, {})
        metadata_df = pd.DataFrame([{"dataset_id": "TEST-1"}])
        ranked_df = pd.DataFrame(
            [
                {
                    "rank": 1,
                    "accession": "GSE12345",
                    "database": "GEO",
                    "species": "Daphnia magna",
                    "data_type": "bulk RNA-seq",
                    "ranking_score": 10,
                }
            ]
        )
        audit_df = pd.DataFrame([{"audit_status": "Needs review"}])
        chemical_df = pd.DataFrame([{"chemical_standard_name": "cadmium"}])
        report = agent.build_weekly_update(metadata_df, ranked_df, audit_df, chemical_df)
        self.assertIn("Albert / Luisa", report)
        self.assertIn("GSE12345", report)
        self.assertIn("cadmium", report)
        self.assertIn("Rows needing audit review: 1", report)


if __name__ == "__main__":
    unittest.main()


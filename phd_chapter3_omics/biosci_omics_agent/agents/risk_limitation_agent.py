"""Risk and limitation assessment agent."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import pandas as pd

from agents import safe_write_csv, yes_no_unknown


class RiskAndLimitationAgent:
    """Identify data risks such as missing metadata, small samples, and annotation uncertainty."""

    def __init__(
        self,
        project_root: Path,
        config: dict[str, Any],
        logger: logging.Logger | None = None,
    ) -> None:
        self.project_root = project_root
        self.config = config
        self.logger = logger or logging.getLogger(__name__)

    def run(self, metadata_df: pd.DataFrame, audit_df: pd.DataFrame) -> pd.DataFrame:
        """Write a risk table and markdown limitation report."""
        audit_by_id = (
            audit_df.set_index("dataset_id").to_dict(orient="index")
            if "dataset_id" in audit_df.columns and not audit_df.empty
            else {}
        )
        risk_rows = []
        for _, row in metadata_df.iterrows():
            audit = audit_by_id.get(row.get("dataset_id", ""), {})
            risk_rows.append(self.assess_record(row, audit))
        risk_df = pd.DataFrame(risk_rows)
        safe_write_csv(
            risk_df,
            [
                self.project_root / "risk_and_limitations.csv",
                self.project_root / "data" / "metadata" / "risk_and_limitations.csv",
            ],
        )
        self._write_report(risk_df)
        return risk_df

    def assess_record(
        self,
        row: pd.Series | dict[str, Any],
        audit_row: pd.Series | dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Return a testable risk assessment for one dataset row."""
        audit_row = audit_row or {}
        risks: list[str] = []
        actions: list[str] = []

        if self._has_missing_metadata(row, audit_row):
            risks.append("missing metadata")
            actions.append("Manually curate dose, duration, tissue/cell type, controls, and sample count.")
        if not self._sample_size_is_sufficient(row.get("sample_size", "")):
            risks.append("small or unknown sample size")
            actions.append("Confirm replicate structure before differential expression.")
        if yes_no_unknown(row.get("processed_data_available")) != "Yes":
            risks.append("processed data availability unclear")
            actions.append("Inspect source file list and prefer processed matrices before raw reads.")
        if str(row.get("species", "")).lower() == "daphnia magna":
            risks.append("Daphnia annotation uncertainty")
            actions.append("Record gene annotation source and consider pathway-level interpretation.")
        if yes_no_unknown(row.get("control_available")) != "Yes":
            risks.append("control design unclear")
            actions.append("Confirm matched control samples from source metadata.")
        if "paper" in str(audit_row.get("audit_issues", "")).lower():
            risks.append("publication link missing")
            actions.append("Add DOI, PubMed, or source publication link where available.")

        if not risks:
            risks.append("low metadata-level risk")
            actions.append("Proceed to source-record confirmation and small reproducible analysis.")

        return {
            "dataset_id": row.get("dataset_id", ""),
            "accession": row.get("accession", ""),
            "risk_level": self._risk_level(risks),
            "risks": "; ".join(dict.fromkeys(risks)),
            "recommended_actions": "; ".join(dict.fromkeys(actions)),
            "limitation_note": self._limitation_note(row, risks),
        }

    def _has_missing_metadata(
        self,
        row: pd.Series | dict[str, Any],
        audit_row: pd.Series | dict[str, Any],
    ) -> bool:
        missing = str(row.get("missing_metadata_fields", "") or audit_row.get("missing_metadata_fields", ""))
        return bool(missing.strip())

    def _sample_size_is_sufficient(self, value: Any) -> bool:
        match = re.search(r"\d+", str(value or ""))
        if not match:
            return False
        return int(match.group(0)) >= 6

    def _risk_level(self, risks: list[str]) -> str:
        high_risk_terms = {
            "missing metadata",
            "small or unknown sample size",
            "control design unclear",
            "processed data availability unclear",
        }
        count = sum(risk in high_risk_terms for risk in risks)
        if count >= 3:
            return "High"
        if count >= 1:
            return "Medium"
        return "Low"

    def _limitation_note(self, row: pd.Series | dict[str, Any], risks: list[str]) -> str:
        accession = row.get("accession", "This dataset")
        return (
            f"{accession} should not be used for thesis-level conclusions until "
            f"these limitations are addressed: {', '.join(dict.fromkeys(risks))}."
        )

    def _write_report(self, risk_df: pd.DataFrame) -> None:
        path = self.project_root / "reports" / "risk_and_limitations.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Risk and Limitation Report",
            "",
            "This report highlights dataset weaknesses before downstream analysis.",
            "",
        ]
        if risk_df.empty:
            lines.append("No risks assessed because no metadata rows were available.")
        else:
            counts = risk_df["risk_level"].value_counts().to_dict()
            lines.extend(["## Risk Levels", ""])
            for level, count in counts.items():
                lines.append(f"- {level}: {count}")
            lines.extend(["", "## Highest Priority Limitations", ""])
            high_or_medium = risk_df[risk_df["risk_level"].isin(["High", "Medium"])].head(10)
            for _, row in high_or_medium.iterrows():
                lines.append(f"- {row.get('accession', '')}: {row.get('risks', '')}")
        path.write_text("\n".join(lines), encoding="utf-8")


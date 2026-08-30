from __future__ import annotations

from typing import List

import pandas as pd


class CrowdAnalysisAgent:
    """Evaluates room conditions and assigns issue labels."""

    def analyze(self, observation: pd.DataFrame) -> pd.DataFrame:
        analysis = observation.copy()
        analysis["issues"] = analysis.apply(self._collect_issues, axis=1)
        analysis["status"] = analysis["issues"].apply(self._derive_status)
        analysis["status_reason"] = analysis["issues"].apply(
            lambda issues: ", ".join(issues) if issues else "No major issues detected"
        )
        return analysis[
            ["room_name", "theme", "status", "status_reason", "issues"]
        ].copy()

    def _collect_issues(self, row: pd.Series) -> List[str]:
        issues: List[str] = []
        if not row["is_accessible"]:
            issues.append("inaccessible")
        if row["visitor_density"] >= 80:
            issues.append("crowded")
        if row["waiting_time"] >= 18:
            issues.append("long wait")
        if row["noise_level"] >= 75:
            issues.append("noisy")
        if row["temperature"] > 27:
            issues.append("uncomfortable")
        return issues

    def _derive_status(self, issues: List[str]) -> str:
        if "inaccessible" in issues:
            return "avoid"
        if "crowded" in issues and "long wait" in issues:
            return "crowded"
        if "noisy" in issues:
            return "noisy"
        if "uncomfortable" in issues:
            return "uncomfortable"
        return "suitable"

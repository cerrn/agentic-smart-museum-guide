from __future__ import annotations

from typing import Dict

import pandas as pd


class PersonalizationAgent:
    """Scores how well each room fits a visitor profile."""

    def score_preferences(self, observation: pd.DataFrame, visitor_profile: Dict) -> pd.DataFrame:
        scored = observation.copy()
        scored["interest_match_bonus"] = scored["theme"].apply(
            lambda theme: 40 if theme == visitor_profile["interest"] else 0
        )
        scored["less_preferred_penalty"] = scored["theme"].apply(
            lambda theme: -30 if theme in visitor_profile["less_preferred_themes"] else 0
        )
        scored["crowd_tolerance_adjustment"] = scored["visitor_density"].apply(
            lambda density: self._crowd_adjustment(density, visitor_profile["crowd_tolerance"])
        )
        return scored

    def _crowd_adjustment(self, density: float, tolerance: str) -> float:
        if tolerance == "high":
            return 8 if density < 50 else 0
        if tolerance == "medium":
            return -8 if density > 75 else 4 if density < 45 else 0
        return -18 if density > 70 else 6 if density < 45 else -4

from __future__ import annotations

from typing import Dict, List

import pandas as pd


class RoutePlannerAgent:
    """Calculates room route scores and selects the final route."""

    def plan(
        self,
        personalized_data: pd.DataFrame,
        room_status: pd.DataFrame,
        visitor_profile: Dict,
        unvisited_rooms: List[str],
    ) -> Dict:
        duration_config = self._get_duration_config(visitor_profile["visit_duration"])
        unvisited_room_set = set(unvisited_rooms)
        merged = personalized_data.merge(
            room_status[["room_name", "status", "status_reason"]],
            on="room_name",
            how="left",
        )
        merged["is_unvisited"] = merged["room_name"].isin(unvisited_room_set)
        merged["route_score"] = merged.apply(
            lambda row: self._calculate_score(row, duration_config),
            axis=1,
        )
        merged = merged.sort_values(by="route_score", ascending=False).reset_index(drop=True)

        route_length = duration_config["route_length"]
        recommended = merged.head(route_length)
        recommended_names = set(recommended["room_name"].tolist())
        avoided = merged[
            (~merged["room_name"].isin(recommended_names))
            & ((merged["route_score"] < 0) | (merged["status"] == "avoid"))
        ].copy().sort_values(by="route_score", ascending=True)

        return {
            "scored_rooms": merged,
            "recommended_route": recommended.to_dict(orient="records"),
            "avoided_rooms": avoided.to_dict(orient="records"),
            "unvisited_boost_applied": bool(unvisited_room_set),
        }

    def _get_duration_config(self, visit_duration: str) -> Dict[str, float]:
        duration_configs = {
            "short": {
                "route_length": 2,
                "waiting_time_penalty": 2.2,
                "popularity_weight": 0.2,
            },
            "medium": {
                "route_length": 3,
                "waiting_time_penalty": 1.5,
                "popularity_weight": 0.3,
            },
            "long": {
                "route_length": 5,
                "waiting_time_penalty": 1.0,
                "popularity_weight": 0.4,
            },
        }
        return duration_configs[visit_duration]

    def _calculate_score(self, row: pd.Series, duration_config: Dict[str, float]) -> float:
        score = 0.0
        score += row["interest_match_bonus"]
        score += duration_config["popularity_weight"] * row["exhibit_popularity"]
        score -= 0.4 * row["visitor_density"]
        score -= duration_config["waiting_time_penalty"] * row["waiting_time"]
        score -= 0.5 * max(0, row["noise_level"] - 60)
        score += row["less_preferred_penalty"]
        score += row["crowd_tolerance_adjustment"]
        if row["is_unvisited"]:
            score += 20

        if row["temperature"] > 27:
            score -= 15
        if not row["is_accessible"]:
            score -= 100

        return round(score, 2)

from __future__ import annotations

import pandas as pd


class MonitoringAgent:
    """Converts simulator output into a normalized observation table."""

    def observe(self, room_data: pd.DataFrame) -> pd.DataFrame:
        observation = room_data.copy()
        numeric_columns = [
            "visitor_density",
            "waiting_time",
            "noise_level",
            "temperature",
            "exhibit_popularity",
        ]

        for column in numeric_columns:
            observation[column] = pd.to_numeric(observation[column], errors="coerce")

        observation["is_accessible"] = observation["is_accessible"].astype(bool)
        return observation

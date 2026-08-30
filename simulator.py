from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import random
from typing import Dict, List

import pandas as pd


ROOMS = [
    {"room_name": "History Hall", "theme": "history"},
    {"room_name": "Ancient Civilizations", "theme": "history"},
    {"room_name": "Art Gallery", "theme": "art"},
    {"room_name": "Modern Art Room", "theme": "art"},
    {"room_name": "Science Zone", "theme": "science"},
    {"room_name": "Technology Lab", "theme": "technology"},
    {"room_name": "Children Discovery Area", "theme": "education"},
    {"room_name": "Space Exploration Room", "theme": "science"},
]

SCENARIO_DESCRIPTIONS = {
    "Normal Day": "Balanced room conditions across the museum.",
    "Crowded History Hall": "History-focused rooms are crowded and noisy.",
    "Technology Visitor": "Technology Lab is highly attractive and efficient.",
    "Peak Hour Museum": "Most rooms are crowded except a few quieter spaces.",
    "Less Preferred Art Theme": "Art rooms remain available, but user preference can lower their priority.",
    "Accessibility Issue": "One or two rooms are inaccessible and must be excluded.",
}


@dataclass(frozen=True)
class ScenarioConfig:
    name: str
    seed: int


def _bounded(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def _base_room_data(seed: int) -> List[Dict]:
    random.seed(seed)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows: List[Dict] = []

    for room in ROOMS:
        rows.append(
            {
                "timestamp": timestamp,
                "room_name": room["room_name"],
                "theme": room["theme"],
                "visitor_density": random.randint(35, 65),
                "waiting_time": random.randint(4, 14),
                "noise_level": random.randint(42, 67),
                "temperature": random.randint(20, 26),
                "exhibit_popularity": random.randint(50, 88),
                "is_accessible": True,
            }
        )

    return rows


def _find_room(rows: List[Dict], room_name: str) -> Dict:
    return next(row for row in rows if row["room_name"] == room_name)


def _apply_normal_day(rows: List[Dict]) -> None:
    for row in rows:
        row["visitor_density"] = int(_bounded(row["visitor_density"], 30, 60))
        row["waiting_time"] = int(_bounded(row["waiting_time"], 3, 12))
        row["noise_level"] = int(_bounded(row["noise_level"], 40, 65))


def _apply_crowded_history(rows: List[Dict]) -> None:
    for room_name in ("History Hall", "Ancient Civilizations"):
        row = _find_room(rows, room_name)
        row.update(
            {
                "visitor_density": 92,
                "waiting_time": 26,
                "noise_level": 84,
                "temperature": 28,
                "exhibit_popularity": 90,
            }
        )


def _apply_technology_visitor(rows: List[Dict]) -> None:
    tech_room = _find_room(rows, "Technology Lab")
    tech_room.update(
        {
            "visitor_density": 22,
            "waiting_time": 2,
            "noise_level": 46,
            "temperature": 22,
            "exhibit_popularity": 96,
        }
    )
    science_room = _find_room(rows, "Science Zone")
    science_room.update(
        {
            "visitor_density": 38,
            "waiting_time": 5,
            "noise_level": 52,
            "temperature": 23,
            "exhibit_popularity": 84,
        }
    )


def _apply_peak_hour(rows: List[Dict]) -> None:
    for row in rows:
        row.update(
            {
                "visitor_density": random.randint(72, 94),
                "waiting_time": random.randint(16, 28),
                "noise_level": random.randint(65, 86),
                "temperature": random.randint(25, 29),
            }
        )

    for room_name in ("Modern Art Room", "Children Discovery Area"):
        row = _find_room(rows, room_name)
        row.update(
            {
                "visitor_density": 34,
                "waiting_time": 6,
                "noise_level": 50,
                "temperature": 23,
                "exhibit_popularity": 72,
            }
        )


def _apply_visitor_avoids_art(rows: List[Dict]) -> None:
    for room_name in ("Art Gallery", "Modern Art Room"):
        row = _find_room(rows, room_name)
        row.update(
            {
                "visitor_density": 36 if room_name == "Art Gallery" else 32,
                "waiting_time": 4,
                "noise_level": 48,
                "temperature": 22,
                "exhibit_popularity": 87,
            }
        )


def _apply_accessibility_issue(rows: List[Dict]) -> None:
    _find_room(rows, "Space Exploration Room")["is_accessible"] = False
    _find_room(rows, "Technology Lab")["is_accessible"] = False


SCENARIO_HANDLERS = {
    "Normal Day": _apply_normal_day,
    "Crowded History Hall": _apply_crowded_history,
    "Technology Visitor": _apply_technology_visitor,
    "Peak Hour Museum": _apply_peak_hour,
    "Less Preferred Art Theme": _apply_visitor_avoids_art,
    "Accessibility Issue": _apply_accessibility_issue,
}


def generate_simulated_iot_data(scenario_name: str) -> pd.DataFrame:
    scenario_index = list(SCENARIO_HANDLERS.keys()).index(scenario_name) + 1
    rows = _base_room_data(seed=100 + scenario_index)
    SCENARIO_HANDLERS[scenario_name](rows)
    return pd.DataFrame(rows)

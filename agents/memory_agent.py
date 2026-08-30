from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
from typing import Dict, List, Set


class MemoryAgent:
    """Stores and retrieves prior route decisions."""

    def __init__(self, memory_path: str) -> None:
        self.memory_path = Path(memory_path)
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.memory_path.exists():
            self.memory_path.write_text("[]", encoding="utf-8")

    def load_history(self) -> List[Dict]:
        try:
            return json.loads(self.memory_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def save_decision(
        self,
        visitor_profile: Dict,
        scenario_name: str,
        recommended_route: List[Dict],
        avoided_rooms: List[Dict],
        explanation: Dict[str, object],
    ) -> None:
        history = self.load_history()
        history.append(
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "visitor_profile": visitor_profile,
                "selected_scenario": scenario_name,
                "recommended_route": [room["room_name"] for room in recommended_route],
                "visited_rooms": [room["room_name"] for room in recommended_route],
                "avoided_rooms": [room["room_name"] for room in avoided_rooms[:5]],
                "explanation": explanation,
            }
        )
        self.memory_path.write_text(json.dumps(history, indent=2), encoding="utf-8")

    def get_visited_rooms(self, visitor_name: str) -> Set[str]:
        visited_rooms: Set[str] = set()
        for record in self.load_history():
            profile = record.get("visitor_profile", {})
            if profile.get("visitor_name") != visitor_name:
                continue

            stored_rooms = record.get("visited_rooms")
            if stored_rooms is None:
                stored_rooms = record.get("recommended_route", [])

            visited_rooms.update(stored_rooms)

        return visited_rooms

    def get_unvisited_rooms(self, visitor_name: str, all_room_names: List[str]) -> List[str]:
        visited_rooms = self.get_visited_rooms(visitor_name)
        return [room_name for room_name in all_room_names if room_name not in visited_rooms]

    def clear_history(self) -> None:
        self.memory_path.write_text("[]", encoding="utf-8")

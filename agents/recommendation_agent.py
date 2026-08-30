from __future__ import annotations

from typing import Dict, List


class RecommendationAgent:
    """Builds human-readable route explanations."""

    def build_recommendation(
        self,
        visitor_profile: Dict,
        scenario_name: str,
        recommended_route: List[Dict],
        avoided_rooms: List[Dict],
        previously_visited_rooms: List[str],
        unvisited_rooms: List[str],
    ) -> Dict[str, object]:
        visit_duration = visitor_profile["visit_duration"]
        unvisited_room_set = set(unvisited_rooms)
        less_preferred_themes = visitor_profile["less_preferred_themes"]
        recommended_lines = []
        for item in recommended_route:
            reasons = []
            if item["theme"] == visitor_profile["interest"]:
                reasons.append("matches the visitor's main interest")
            if item["visitor_density"] < 50:
                reasons.append("has manageable crowd levels")
            if item["waiting_time"] <= 8:
                reasons.append("keeps waiting time low")
            if item["is_accessible"]:
                reasons.append("is accessible")
            if item["room_name"] in unvisited_room_set:
                reasons.append("has not been visited by this visitor before")
            if item["theme"] in less_preferred_themes:
                reasons.append("remained eligible even though its theme is less preferred")
            if not reasons:
                reasons.append("offers a balanced overall score")

            recommended_lines.append(
                f'{item["room_name"]} ({item["theme"]}) scored {item["route_score"]} because it '
                + ", ".join(reasons[:3])
                + "."
            )

        avoided_lines = []
        for item in avoided_rooms[:4]:
            reasons = []
            if not item["is_accessible"]:
                reasons.append("it is not accessible")
            if item["visitor_density"] >= 80:
                reasons.append("visitor density is very high")
            if item["waiting_time"] >= 18:
                reasons.append("waiting time is long")
            if item["theme"] in less_preferred_themes:
                reasons.append("its theme was marked as less preferred")
            if item["temperature"] > 27:
                reasons.append("temperature is uncomfortable")
            if item["noise_level"] >= 75:
                reasons.append("noise is high")
            if not reasons:
                reasons.append("its overall score was weaker than the selected route")

            avoided_lines.append(
                f'{item["room_name"]} was deprioritized because ' + ", ".join(reasons[:3]) + "."
            )

        reasoning = (
            f'In the "{scenario_name}" scenario, the agent first observed simulated IoT signals, '
            f'then compared room conditions with the visitor profile. It prioritized {visitor_profile["interest"]} '
            "content when conditions were favorable, reduced scores for crowded or uncomfortable rooms, "
            "and lowered the priority of less preferred themes without removing them completely. The final route balances interest fit, "
            "waiting time, crowd conditions, accessibility, and overall comfort in a way that is easy to explain "
            "during a classroom demo."
        )
        duration_reasoning = self._build_duration_reasoning(visit_duration)
        memory_reasoning = self._build_memory_reasoning(previously_visited_rooms, recommended_route, unvisited_room_set)
        less_preferred_reasoning = self._build_less_preferred_reasoning(
            less_preferred_themes,
            recommended_route,
            avoided_rooms,
        )

        return {
            "recommended_explanations": recommended_lines,
            "avoided_explanations": avoided_lines,
            "agent_reasoning": f"{duration_reasoning} {less_preferred_reasoning} {memory_reasoning} {reasoning}",
        }

    def _build_duration_reasoning(self, visit_duration: str) -> str:
        if visit_duration == "short":
            return (
                "Because the visitor selected a short visit, the agent prioritized rooms with lower "
                "waiting time and recommended only the top 2 rooms."
            )
        if visit_duration == "medium":
            return (
                "Because the visitor selected a medium visit, the agent recommended a balanced 3-room route."
            )
        return (
            "Because the visitor selected a long visit, the agent included more rooms and gave slightly "
            "more weight to popular exhibits."
        )

    def _build_memory_reasoning(
        self,
        previously_visited_rooms: List[str],
        recommended_route: List[Dict],
        unvisited_room_set: set,
    ) -> str:
        if not previously_visited_rooms:
            return (
                "This appears to be the visitor's first recorded session, so every room was treated as unexplored."
            )

        boosted_rooms = [
            room["room_name"] for room in recommended_route if room["room_name"] in unvisited_room_set
        ]
        if boosted_rooms:
            room_list = ", ".join(boosted_rooms[:2])
            room_phrase = (
                f"{room_list} was included partly because it has not been visited by this visitor before."
                if len(boosted_rooms[:2]) == 1
                else f"{room_list} were included partly because they have not been visited by this visitor before."
            )
            return (
                "The agent gave a small priority boost to rooms that the visitor has not visited in previous "
                f"sessions. This helps the visitor explore new parts of the museum while still considering crowd "
                f"density, waiting time, and personal interests. {room_phrase}"
            )

        return (
            "The agent checked memory for unvisited rooms, but other constraints such as accessibility, waiting "
            "time, or crowd conditions remained more important in the final route."
        )

    def _build_less_preferred_reasoning(
        self,
        less_preferred_themes: List[str],
        recommended_route: List[Dict],
        avoided_rooms: List[Dict],
    ) -> str:
        if not less_preferred_themes:
            return "No less preferred themes were selected for this run."

        penalized_room_names = [
            room["room_name"]
            for room in recommended_route + avoided_rooms
            if room["theme"] in less_preferred_themes
        ]
        unique_penalized_rooms = []
        for room_name in penalized_room_names:
            if room_name not in unique_penalized_rooms:
                unique_penalized_rooms.append(room_name)

        theme_list = ", ".join(less_preferred_themes)
        if unique_penalized_rooms:
            room_list = ", ".join(unique_penalized_rooms[:4])
            return (
                f"The visitor marked {theme_list} as less preferred, so related rooms such as {room_list} "
                "received a lower priority. However, they were not completely removed from consideration."
            )

        return (
            f"The visitor marked {theme_list} as less preferred, so those themes received a lower priority. "
            "However, they were not completely removed from consideration."
        )

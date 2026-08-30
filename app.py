from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from agents.crowd_analysis_agent import CrowdAnalysisAgent
from agents.memory_agent import MemoryAgent
from agents.monitoring_agent import MonitoringAgent
from agents.personalization_agent import PersonalizationAgent
from agents.recommendation_agent import RecommendationAgent
from agents.route_planner_agent import RoutePlannerAgent
from simulator import SCENARIO_DESCRIPTIONS, generate_simulated_iot_data


BASE_DIR = Path(__file__).resolve().parent
MEMORY_PATH = BASE_DIR / "data" / "memory.json"


def initialize_state() -> None:
    if "room_data" not in st.session_state:
        st.session_state.room_data = pd.DataFrame()
    if "analysis_data" not in st.session_state:
        st.session_state.analysis_data = pd.DataFrame()
    if "result_bundle" not in st.session_state:
        st.session_state.result_bundle = None
    if "generated_scenario" not in st.session_state:
        st.session_state.generated_scenario = None


def run_agent_pipeline(visitor_profile: dict, scenario_name: str, room_data: pd.DataFrame) -> dict:
    monitoring_agent = MonitoringAgent()
    crowd_analysis_agent = CrowdAnalysisAgent()
    personalization_agent = PersonalizationAgent()
    route_planner_agent = RoutePlannerAgent()
    recommendation_agent = RecommendationAgent()
    memory_agent = MemoryAgent(str(MEMORY_PATH))

    observation = monitoring_agent.observe(room_data)
    analysis = crowd_analysis_agent.analyze(observation)
    personalized = personalization_agent.score_preferences(observation, visitor_profile)
    all_room_names = observation["room_name"].tolist()
    previously_visited_rooms = sorted(
        memory_agent.get_visited_rooms(visitor_profile["visitor_name"])
    )
    unvisited_rooms = memory_agent.get_unvisited_rooms(
        visitor_profile["visitor_name"],
        all_room_names,
    )
    route_bundle = route_planner_agent.plan(
        personalized,
        analysis,
        visitor_profile,
        unvisited_rooms,
    )
    explanation = recommendation_agent.build_recommendation(
        visitor_profile=visitor_profile,
        scenario_name=scenario_name,
        recommended_route=route_bundle["recommended_route"],
        avoided_rooms=route_bundle["avoided_rooms"],
        previously_visited_rooms=previously_visited_rooms,
        unvisited_rooms=unvisited_rooms,
    )

    return {
        "observation": observation,
        "analysis": analysis,
        "scored_rooms": route_bundle["scored_rooms"],
        "recommended_route": route_bundle["recommended_route"],
        "avoided_rooms": route_bundle["avoided_rooms"],
        "explanation": explanation,
        "previously_visited_rooms": previously_visited_rooms,
        "unvisited_rooms": unvisited_rooms,
        "unvisited_boost_applied": route_bundle["unvisited_boost_applied"],
    }


def main() -> None:
    st.set_page_config(page_title="Smart Museum Guide", page_icon="museum", layout="wide")
    initialize_state()
    memory_agent = MemoryAgent(str(MEMORY_PATH))

    st.title("Agentic AI-Based Smart Museum Guide")
    st.write(
        "This dashboard simulates museum IoT conditions and uses a modular agentic AI pipeline "
        "to recommend visitor-friendly routes."
    )

    with st.sidebar:
        st.header("Visitor Controls")
        visitor_name = st.text_input("Visitor Name", value="Demo Visitor")
        visitor_interest = st.selectbox(
            "Visitor Interest",
            ["history", "art", "science", "technology", "education"],
        )
        visit_duration = st.selectbox("Visit Duration", ["short", "medium", "long"], index=1)
        crowd_tolerance = st.selectbox("Crowd Tolerance", ["low", "medium", "high"], index=1)
        scenario_name = st.selectbox("Scenario", list(SCENARIO_DESCRIPTIONS.keys()))
        less_preferred_themes = st.multiselect(
            "Less Preferred Themes",
            ["history", "art", "science", "technology", "education"],
            help="Select themes the visitor is less interested in. These themes will receive a lower score but will not be completely excluded.",
        )

        st.caption(SCENARIO_DESCRIPTIONS[scenario_name])

        if st.button("Generate Simulated IoT Data", use_container_width=True):
            st.session_state.room_data = generate_simulated_iot_data(scenario_name)
            st.session_state.result_bundle = None
            st.session_state.analysis_data = pd.DataFrame()
            st.session_state.generated_scenario = scenario_name
            st.success("Simulated IoT data generated.")

        if st.button("Run Agentic AI", use_container_width=True):
            if (
                st.session_state.room_data.empty
                or st.session_state.generated_scenario != scenario_name
            ):
                st.session_state.room_data = generate_simulated_iot_data(scenario_name)
                st.session_state.generated_scenario = scenario_name

            visitor_profile = {
                "visitor_name": visitor_name,
                "interest": visitor_interest,
                "visit_duration": visit_duration,
                "crowd_tolerance": crowd_tolerance,
                "less_preferred_themes": less_preferred_themes,
            }

            result_bundle = run_agent_pipeline(
                visitor_profile=visitor_profile,
                scenario_name=scenario_name,
                room_data=st.session_state.room_data,
            )
            memory_agent.save_decision(
                visitor_profile=visitor_profile,
                scenario_name=scenario_name,
                recommended_route=result_bundle["recommended_route"],
                avoided_rooms=result_bundle["avoided_rooms"],
                explanation=result_bundle["explanation"],
            )
            st.session_state.result_bundle = result_bundle
            st.session_state.analysis_data = result_bundle["analysis"]
            st.success("Agentic AI pipeline completed.")

        if st.button("Clear Memory", use_container_width=True):
            memory_agent.clear_history()
            st.success("Decision history cleared.")

    left_col, right_col = st.columns([1.45, 1])

    with left_col:
        st.subheader("Simulated IoT Room Data")
        if st.session_state.room_data.empty:
            st.info("Generate a scenario to view simulated room conditions.")
        else:
            st.dataframe(st.session_state.room_data, use_container_width=True)
            chart_data = st.session_state.room_data.set_index("room_name")["visitor_density"]
            st.bar_chart(chart_data)

        st.subheader("Room Status Analysis")
        if st.session_state.analysis_data.empty:
            st.info("Run the agentic AI pipeline to evaluate room conditions.")
        else:
            display_analysis = st.session_state.analysis_data.drop(columns=["issues"])
            st.dataframe(display_analysis, use_container_width=True)

    with right_col:
        st.subheader("Recommended Route")
        result_bundle = st.session_state.result_bundle
        if not result_bundle:
            st.info("Run Agentic AI to see route recommendations and explanations.")
        else:
            for index, room in enumerate(result_bundle["recommended_route"], start=1):
                st.markdown(
                    f"**{index}. {room['room_name']}**  \n"
                    f"Theme: `{room['theme']}` | Score: `{room['route_score']}` | "
                    f"Status: `{room['status']}`"
                )

            st.subheader("Avoided Rooms and Reasons")
            if result_bundle["explanation"]["avoided_explanations"]:
                for line in result_bundle["explanation"]["avoided_explanations"]:
                    st.write(f"- {line}")
            else:
                st.write("No rooms needed to be strongly avoided in this run.")

            st.subheader("Agent Reasoning")
            for line in result_bundle["explanation"]["recommended_explanations"]:
                st.write(f"- {line}")
            st.info(result_bundle["explanation"]["agent_reasoning"])

            st.subheader("Memory-Based Personalization")
            previously_visited_rooms = result_bundle["previously_visited_rooms"]
            unvisited_rooms = result_bundle["unvisited_rooms"]
            st.write(
                "**Previously visited rooms:** "
                + (", ".join(previously_visited_rooms) if previously_visited_rooms else "None yet")
            )
            st.write(
                "**Unvisited rooms:** "
                + (", ".join(unvisited_rooms) if unvisited_rooms else "All rooms have been visited")
            )
            st.write(
                f"**Unvisited room boost applied:** "
                f"{'Yes' if result_bundle['unvisited_boost_applied'] else 'No'}"
            )

    st.subheader("Decision History")
    history = memory_agent.load_history()
    if history:
        history_table = pd.DataFrame(history)
        st.dataframe(history_table, use_container_width=True)
    else:
        st.info("No previous decisions have been stored yet.")


if __name__ == "__main__":
    main()

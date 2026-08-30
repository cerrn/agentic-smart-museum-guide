# Agentic AI-Based Smart Museum Guide Using Simulated IoT Visitor Data

## Project Overview

This project demonstrates a smart museum guide built with Python and Streamlit. Instead of reading from physical IoT devices, the system generates simulated room conditions such as visitor density, waiting time, noise, temperature, popularity, and accessibility. The application then uses a simple agentic AI pipeline to observe the environment, analyze room quality, personalize scores for a visitor, plan a route, explain the decision, and store the result in memory.

The project is designed to be easy to run, easy to explain in class, and easy to demonstrate to a teacher without needing external hardware or paid APIs.

## Why No Physical IoT Hardware Is Needed

Physical IoT hardware is not required because the goal is to demonstrate the logic of an IoT-driven intelligent system rather than deploy a real sensor network. Simulated IoT data still represents a smart museum environment because each room receives sensor-like values that can change based on a scenario. This allows the system to reason over a dynamic environment in a realistic and controllable way.

## Agentic AI Workflow

1. **Perception through MonitoringAgent**  
   Cleans and normalizes raw simulated room data.

2. **Analysis through CrowdAnalysisAgent**  
   Detects crowded, noisy, uncomfortable, or inaccessible rooms.

3. **Personalization through PersonalizationAgent**  
   Scores rooms according to visitor interests, crowd tolerance, and less preferred themes.

4. **Planning through RoutePlannerAgent**  
   Computes route scores and selects the best rooms for the visit duration. Short visits prefer efficiency and fewer rooms, while long visits allow broader and more popularity-aware routes.

5. **Explanation through RecommendationAgent**  
   Produces human-readable reasons for recommended and avoided rooms.

6. **Memory through MemoryAgent**  
   Saves earlier decisions into `data/memory.json`, tracks visited rooms, and boosts unvisited rooms in later sessions.

## Project Structure

```text
smart_museum_agentic_ai/
|-- app.py
|-- simulator.py
|-- agents/
|   |-- monitoring_agent.py
|   |-- crowd_analysis_agent.py
|   |-- personalization_agent.py
|   |-- route_planner_agent.py
|   |-- recommendation_agent.py
|   |-- memory_agent.py
|-- data/
|   |-- memory.json
|-- requirements.txt
|-- README.md
```

## Simulated Museum Rooms

- History Hall
- Ancient Civilizations
- Art Gallery
- Modern Art Room
- Science Zone
- Technology Lab
- Children Discovery Area
- Space Exploration Room

## How to Install and Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

Run the commands inside the `smart_museum_agentic_ai` folder.

## Dashboard Features

- Project title and short description
- Sidebar visitor controls
- Visit duration control that changes route length and scoring behavior
- Scenario selection
- Simulated IoT room data table
- Room status analysis table
- Recommended route
- Avoided rooms and reasons
- Agent reasoning explanation
- Memory-Based Personalization section with visited and unvisited rooms
- Decision history loaded from `memory.json`
- Visitor density chart by room

## Scenarios

The project includes deterministic demo scenarios so the behavior is easy to control during a presentation:

- **Normal Day**: balanced room conditions, mostly interest-driven recommendations
- **Crowded History Hall**: history rooms become crowded, noisy, and slow
- **Technology Visitor**: Technology Lab becomes the strongest recommendation
- **Peak Hour Museum**: most rooms are crowded, a few rooms remain efficient
- **Less Preferred Art Theme**: art rooms remain possible, but a less preferred theme can lower their scores
- **Accessibility Issue**: inaccessible rooms are automatically excluded

Visit duration also changes the route-planning behavior:

- **Short visit**: recommends the top 2 rooms, increases waiting-time penalty, and reduces popularity weight
- **Medium visit**: recommends the top 3 rooms with balanced scoring
- **Long visit**: recommends the top 5 rooms, lowers waiting-time penalty, and increases popularity weight

The system also uses `memory.json` to remember which rooms were recommended and treated as visited in previous sessions. In later runs, the agent gives a small score boost to unvisited rooms. This demonstrates memory-based adaptation in Agentic AI.

## Demo Scenarios

### Demo 1: Personalized recommendation in normal conditions

- Select scenario: Normal Day
- Select visitor interest: history
- Select crowd tolerance: medium
- Click `Generate Simulated IoT Data`
- Click `Run Agentic AI`

Expected result:  
The agent recommends history-themed rooms because they match the visitor's interest.

### Demo 2: Dynamic decision change due to crowd

- Select scenario: Crowded History Hall
- Select visitor interest: history
- Select crowd tolerance: low
- Run the system

Expected result:  
The agent avoids or lowers the priority of History Hall and Ancient Civilizations because they are crowded and have long waiting times. It recommends alternative rooms and explains the decision.

### Demo 3: Technology visitor route

- Select scenario: Technology Visitor
- Select visitor interest: technology
- Run the system

Expected result:  
Technology Lab appears as the first recommended room because it matches the visitor's interest and has good IoT conditions.

### Demo 4: Less preferred theme adaptation

- Select scenario: Normal Day
- Select visitor interest: science
- Select less preferred themes: art
- Run the system

Expected result:  
The agent gives lower priority to Art Gallery and Modern Art Room because art is marked as a less preferred theme. It should explain that art rooms are not banned, only penalized.

### Demo 5: Peak hour crowd-aware route

- Select scenario: Peak Hour Museum
- Select visitor interest: science
- Select crowd tolerance: low
- Run the system

Expected result:  
The agent recommends a route that avoids the most crowded rooms and minimizes waiting time.

### Demo 6: Visit duration effect

- Select scenario: Normal Day
- Select visitor interest: science
- Run once with `visit_duration = short`
- Run again with `visit_duration = long`

Expected result:  
Short visit should recommend fewer rooms and avoid rooms with longer waiting times. Long visit should recommend more rooms and may include popular rooms even if they have moderate waiting time.

### Demo 7: Unvisited room preference boost

1. Select visitor name: Fatma
2. Select scenario: Normal Day
3. Select interest: history
4. Run the agent once
5. Check memory: the recommended rooms are saved as visited rooms
6. Run the agent again with the same visitor name but a different interest, such as science or technology
7. Observe the `Memory-Based Personalization` section

Expected result:  
The system shows previously visited rooms and unvisited rooms. Rooms that were not visited before receive a score boost, so the route becomes more exploratory instead of repeatedly recommending the same rooms.

## Academic Connection

This project demonstrates an IoT-driven Agentic AI application where the system observes a dynamic environment, reasons over simulated sensor data, plans actions, and adapts recommendations based on memory and visitor context.

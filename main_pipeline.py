import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta
logger = logging.getLogger("travel-concierge")


PLACES = {
    "goa": [
        {"name": "Baga Beach", "type": "beach", "area": "North", "time_needed": 2.0, "popularity": 5},
        {"name": "Calangute Beach", "type": "beach", "area": "North", "time_needed": 1.5, "popularity": 4},
        {"name": "Fort Aguada", "type": "historic", "area": "North", "time_needed": 1.5, "popularity": 4},
        {"name": "Anjuna Flea Market", "type": "market", "area": "North", "time_needed": 1.0, "popularity": 4},
        {"name": "Old Goa Churches", "type": "heritage", "area": "Central", "time_needed": 1.5, "popularity": 4},
        {"name": "Chapora Fort", "type": "historic", "area": "North", "time_needed": 1.5, "popularity": 3},
        {"name": "Palolem Beach", "type": "beach", "area": "South", "time_needed": 2.0, "popularity": 4},
    ],

    "manali": [
        {"name": "Hadimba Devi Temple", "type": "temple", "area": "ManaliTown", "time_needed": 1.0, "popularity": 5},
        {"name": "Solang Valley", "type": "nature", "area": "Solang", "time_needed": 3.0, "popularity": 5},
        {"name": "Mall Road", "type": "market", "area": "ManaliTown", "time_needed": 1.5, "popularity": 4},
        {"name": "Vashisht Hot Springs", "type": "relax", "area": "Vashisht", "time_needed": 1.0, "popularity": 4},
        {"name": "Jogini Waterfall", "type": "nature", "area": "ManaliTown", "time_needed": 2.0, "popularity": 4},
    ],

    "jaipur": [
        {"name": "Amber Fort", "type": "historic", "area": "Amber", "time_needed": 3.0, "popularity": 5},
        {"name": "City Palace", "type": "historic", "area": "Center", "time_needed": 2.0, "popularity": 4},
        {"name": "Hawa Mahal", "type": "historic", "area": "Center", "time_needed": 1.0, "popularity": 5},
        {"name": "Jal Mahal", "type": "landmark", "area": "Man Sagar", "time_needed": 1.0, "popularity": 4},
        {"name": "Johari Bazaar", "type": "market", "area": "Old City", "time_needed": 1.5, "popularity": 3},
    ],

    "mumbai": [
        {"name": "Gateway of India", "type": "landmark", "area": "Colaba", "time_needed": 1.5, "popularity": 5},
        {"name": "Colaba Causeway", "type": "market", "area": "Colaba", "time_needed": 2.0, "popularity": 4},
        {"name": "Marine Drive", "type": "beach", "area": "South", "time_needed": 1.5, "popularity": 5},
        {"name": "Juhu Beach", "type": "beach", "area": "Juhu", "time_needed": 2.0, "popularity": 4},
        {"name": "Siddhivinayak Temple", "type": "temple", "area": "Dadar", "time_needed": 1.0, "popularity": 5},
    ],

    "delhi": [
        {"name": "India Gate", "type": "landmark", "area": "Central", "time_needed": 1.0, "popularity": 5},
        {"name": "Qutub Minar", "type": "historic", "area": "South", "time_needed": 1.5, "popularity": 5},
        {"name": "Humayun’s Tomb", "type": "historic", "area": "Central", "time_needed": 1.5, "popularity": 4},
        {"name": "Sarojini Nagar Market", "type": "market", "area": "Southwest", "time_needed": 2.0, "popularity": 4},
        {"name": "Lotus Temple", "type": "temple", "area": "South", "time_needed": 1.0, "popularity": 4},
    ],
}

# Tool 1: SearchPlacesTool


def search_places_tool(destination: str, limit: int = 5, interests: List[str] = None) -> List[Dict[str, Any]]:
    """
    Returns a list of candidate places for a given destination.
    If interests provided, prefer places matching the interest types.
    """
    logger.info(f"SearchPlacesTool: searching places for '{destination}' (limit={limit}, interests={interests})")

    candidates = PLACES.get(destination.lower(), [])

    scored = []
    for p in candidates:
        score = 0
        
        # Interest preference
        if interests and p["type"] in interests:
            score += 2
        
        # Prefer time_needed between 1–2.5 hours
        if 1.0 <= p["time_needed"] <= 2.5:
            score += 1
        
        # Higher popularity = priority
        score += p.get("popularity", 3)
        
        scored.append((score, p))

    # Sort descending by score, ascending by visit time
    scored.sort(key=lambda x: (-x[0], x[1]["time_needed"]))

    results = [p for _, p in scored][:limit]

    logger.info(f"SearchPlacesTool: found {len(results)} places.")
    return results

#print("Search Tool Established properly")

# Tool 2: TravelTimeEstimatorTool


def travel_time_minutes(a: Dict[str, Any], b: Dict[str, Any]) -> int:
    """
    Simple rule-based travel time estimator:
    - same area → ~20 mins
    - nearby area → ~25 mins
    - far areas → ~45 mins
    """
    if a["area"] == b["area"]:
        return 20
    
    # If areas share partial similarity (e.g., ManaliTown, Vashisht)
    if (a["area"] in b["area"]) or (b["area"] in a["area"]):
        return 25
    
    # Otherwise assume farther apart
    return 45





# Session memory (for preferences & last destination)
SESSION = {
    "last_destination": None,
    "preferences": {}
}

def intent_agent(user_prompt: str) -> Dict[str, Any]:
    """
    Extract user destination + preferences (pace & interests).
    """
    logger.info("IntentAgent: parsing user prompt.")
    text = user_prompt.lower()

    # detect destination
    destination = None
    for city in PLACES.keys():
        if city.lower() in text:
            destination = city
            break

    # fallback to last used destination
    if not destination:
        destination = SESSION.get("last_destination")

    # preferences
    prefs = {}
    if "relax" in text:
        prefs["pace"] = "relaxed"
    elif "fast" in text or "quick" in text:
        prefs["pace"] = "fast"
    else:
        prefs["pace"] = SESSION["preferences"].get("pace", "normal")

    # interests
    interests = []
    for interest in ["beach", "historic", "market", "nature", "adventure", "temple", "food"]:
        if interest in text:
            interests.append(interest)
    if interests:
        prefs["interests"] = interests

    # session update
    if destination:
        SESSION["last_destination"] = destination
    SESSION["preferences"].update(prefs)

    logger.info(f"IntentAgent => destination: {destination}, prefs: {prefs}")

    return {
        "destination": destination,
        "preferences": prefs
    }


def search_agent(context: Dict[str, Any], limit: int = 6) -> List[Dict[str, Any]]:
    """
    Calls SearchPlacesTool and returns ranked candidates.
    """
    destination = context.get("destination")
    interests = context.get("preferences", {}).get("interests", None)

    if not destination:
        logger.warning("SearchAgent: No destination detected.")
        return []

    logger.info(f"SearchAgent: fetching places for '{destination}' with interests={interests}")

    candidates = search_places_tool(
        destination=destination,
        limit=limit,
        interests=interests
    )

    return candidates

def build_itinerary_agent(
        candidates: List[Dict[str, Any]],
        start_time_str: str = "09:00",
        end_time_str: str = "19:00",
        pace: str = "normal"
    ) -> Dict[str, Any]:

    logger.info("ItineraryBuilder: building itinerary.")

    fmt = "%H:%M"
    start_time = datetime.strptime(start_time_str, fmt)
    end_time = datetime.strptime(end_time_str, fmt)

    total_available = int((end_time - start_time).total_seconds() // 60)
    current_time = start_time
    remaining = total_available

    timeline = []
    prev_place = None

    if not candidates:
        return {
            "start_time": start_time_str,
            "end_time": end_time_str,
            "total_minutes_available": total_available,
            "total_planned_minutes": 0,
            "stops": []
        }

    for idx, place in enumerate(candidates):
        # visit duration
        visit_min = int(place["time_needed"] * 60)

        if pace == "relaxed":
            visit_min = int(visit_min * 1.25)
        elif pace == "fast":
            visit_min = int(visit_min * 0.85)

        # travel from previous place
        travel_min = 0
        if prev_place:
            travel_min = travel_time_minutes(prev_place, place)

        needed = travel_min + visit_min

        if needed > remaining:
            continue

        # Add travel time
        if travel_min > 0:
            current_time += timedelta(minutes=travel_min)
            remaining -= travel_min

        visit_start = current_time
        visit_end = current_time + timedelta(minutes=visit_min)

        timeline.append({
            "place": place["name"],
            "type": place.get("type"),
            "area": place.get("area"),
            "visit_start": visit_start.strftime("%H:%M"),
            "visit_end": visit_end.strftime("%H:%M"),
            "visit_minutes": visit_min,
            "travel_minutes_from_prev": travel_min
        })

        # update time
        current_time = visit_end
        remaining -= visit_min
        prev_place = place

    total_planned = total_available - remaining

    return {
        "start_time": start_time_str,
        "end_time": end_time_str,
        "total_minutes_available": total_available,
        "total_planned_minutes": total_planned,
        "stops": timeline
    }

def formatter_agent(destination: str, itinerary: Dict[str, Any]) -> str:
    """
    Makes the final human-readable itinerary message with proper line breaks.
    """

    lines = []
    lines.append(f"🗺️ **1-Day Itinerary for {destination.title()}**")
    lines.append(f"⏱ Time Window: {itinerary['start_time']} - {itinerary['end_time']}")
    lines.append("")  # blank line

    if not itinerary["stops"]:
        return "No stops could be planned for this destination."

    # Format each stop
    for s in itinerary["stops"]:
        lines.append(
            f"**{s['visit_start']} – {s['visit_end']}** → {s['place']} "
            f"({s['type']}, area: {s['area']})"
        )

        # Add travel time on its own separate line
        if s["travel_minutes_from_prev"] > 0:
            lines.append(f"🚗 Travel time: ~{s['travel_minutes_from_prev']} min")

        lines.append("")  # blank line after each stop

    # Summary
    lines.append(f"🧮 Total Planned: {round(itinerary['total_planned_minutes'] / 60, 1)} Hours")
    lines.append(f"📍 Stops: {len(itinerary['stops'])}")

    # Join with newline
    return "\n".join(lines)



def evaluate_itinerary(itin: Dict[str, Any]) -> Dict[str, Any]:
    stops = itin.get("stops", [])
    available = itin.get("total_minutes_available", 0)
    planned = itin.get("total_planned_minutes", 0)

    ok_num = 2 <= len(stops) <= 6
    ok_time = planned <= available
    has_key = any(s.get("visit_minutes", 0) >= 120 for s in stops)

    metrics = {
        "num_stops": len(stops),
        "ok_num_stops": ok_num,
        "ok_time": ok_time,
        "has_key_attraction": has_key
    }

    logger.info(f"Evaluation metrics: {metrics}")
    return metrics

def travel_concierge_pipeline(user_prompt: str) -> Dict[str, Any]:
    logger.info("=== New pipeline run ===")

    # Step 1: Intent
    context = intent_agent(user_prompt)
    destination = context.get("destination")

    if not destination:
        return {"text": "❌ No destination detected.", "itinerary": None, "metrics": None}

    # Step 2: Search
    candidates = search_agent(context, limit=6)

    # Step 3: Itinerary builder
    pace = context.get("preferences", {}).get("pace", "normal")
    itinerary = build_itinerary_agent(candidates, pace=pace)

    # Step 4: Evaluate result
    metrics = evaluate_itinerary(itinerary)

    # Step 5: Format final response
    final_text = formatter_agent(destination, itinerary)

    return {
        "text": final_text,
        "itinerary": itinerary,
        "metrics": metrics
    }


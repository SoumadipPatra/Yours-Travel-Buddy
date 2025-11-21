import streamlit as st
from main_pipeline import travel_concierge_pipeline, PLACES

st.set_page_config(page_title="Travel Concierge Agent", page_icon="🧭")

st.title("🧭 Travel Concierge Agent")
st.write("Generate a personalized **1-day itinerary** for your next trip.")

st.sidebar.header("Trip Settings")

destination = st.sidebar.selectbox(
    "Select Destination",
    options=list(PLACES.keys()),
    format_func=lambda x: x.title()
)

pace = st.sidebar.selectbox(
    "Preferred Pace",
    ["normal", "relaxed", "fast"]
)

interests = st.sidebar.multiselect(
    "Select Interests",
    ["beach", "historic", "market", "nature", "adventure", "temple", "food"]
)

if st.sidebar.button("Generate Itinerary"):
    prompt = f"Create a 1 day {pace} itinerary for {destination}"

    if interests:
        prompt += " with interests in " + ", ".join(interests)

    result = travel_concierge_pipeline(prompt)

    st.subheader("🗺️ Itinerary")
    st.write(result["text"])

    st.subheader("📊 Metrics")
    st.json(result["metrics"])
else:
    st.info("Set your trip preferences in the sidebar and click **Generate Itinerary**.")

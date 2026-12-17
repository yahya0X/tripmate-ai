
import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="TripMate | AI Travel Planner",
    page_icon="✈️",
    layout="wide",
)


# Initialize session state
if "trip_id" not in st.session_state:
    st.session_state.trip_id = None

if "status" not in st.session_state:
    st.session_state.status = None

if "itinerary" not in st.session_state:
    st.session_state.itinerary = None

if "error" not in st.session_state:
    st.session_state.error = None


# Page styling
st.markdown(
    """
    <style>
    .main {
        padding-top: 2rem;
    }
    .hero {
        padding: 1.5rem;
        border-radius: 15px;
        background: linear-gradient(120deg, #123456, #2878a8);
        color: white;
        margin-bottom: 2rem;
    }
    .hero h1 {
        color: white;
        margin-bottom: 0.3rem;
    }
    .day-card {
        padding: 1rem;
        border: 1px solid #d9e2ec;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Header
st.markdown(
    """
    <div class="hero">
        <h1>✈️ TripMate</h1>
        <p>Your AI-powered travel planning assistant</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# Sidebar
with st.sidebar:
    st.title("About TripMate")
    st.write(
        "TripMate creates travel itineraries using "
        "AI, retrieves local travel knowledge, "
        "and lets you review plans before approval."
    )

    st.divider()
    st.caption("Powered by LangGraph, RAG, MCP, and Ollama.")


# Trip form
st.header("Plan your trip")

with st.form("trip_form"):
    destination = st.text_input(
        "Destination",
        value="Rome",
        placeholder="e.g. Rome",
    )

    col1, col2 = st.columns(2)

    with col1:
        days = st.number_input(
            "Number of days",
            min_value=1,
            max_value=14,
            value=3,
            step=1,
        )

    with col2:
        budget = st.number_input(
            "Total budget (€)",
            min_value=1.0,
            value=600.0,
            step=50.0,
        )

    interests = st.multiselect(
        "Your interests",
        options=[
            "food",
            "history",
            "architecture",
            "nature",
            "shopping",
            "art",
            "culture",
        ],
        default=["food", "history"],
    )

    submitted = st.form_submit_button(
        "Generate itinerary",
        type="primary",
        use_container_width=True,
    )


# Generate itinerary
if submitted:
    if not destination.strip():
        st.error("Please enter a destination.")
    elif not interests:
        st.error("Please select at least one interest.")
    else:
        st.session_state.trip_id = None
        st.session_state.status = None
        st.session_state.itinerary = None
        st.session_state.error = None

        payload = {
            "destination": destination.strip(),
            "days": int(days),
            "budget": float(budget),
            "interests": interests,
        }

        try:
            with st.spinner("Planning your trip..."):
                response = requests.post(
                    f"{API_URL}/plan",
                    json=payload,
                    timeout=600,
                )
                response.raise_for_status()
                data = response.json()

            st.session_state.trip_id = data["trip_id"]
            st.session_state.status = data["status"]
            st.session_state.itinerary = data.get("itinerary")

        except requests.RequestException as exc:
            st.session_state.error = str(exc)


# Display errors
if st.session_state.error:
    st.error(
        f"Something went wrong: {st.session_state.error}"
    )


# Display itinerary
itinerary = st.session_state.itinerary

if itinerary:
    st.divider()
    st.header("Your itinerary")

    st.write(
        f"**Destination:** {itinerary['destination']}"
    )

    total_cost = itinerary["total_estimated_cost"]
    st.metric(
        "Estimated total cost",
        f"€{total_cost:.2f}",
    )

    for day in itinerary["days"]:
        with st.container(border=True):
            st.subheader(f"Day {day['day']}")

            for activity in day["activities"]:
                st.markdown(f"- {activity}")

            st.caption(
                "Estimated daily cost: "
                f"€{day['estimated_daily_cost']:.2f}"
            )


# Human approval
if st.session_state.status == "pending_approval":
    st.divider()
    st.subheader("Review your itinerary")
    st.info("Your itinerary is waiting for your approval.")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Approve itinerary",
            type="primary",
            use_container_width=True,
        ):
            try:
                with st.spinner("Approving itinerary..."):
                    response = requests.post(
                        f"{API_URL}/trips/"
                        f"{st.session_state.trip_id}/approval",
                        json={"approved": True},
                        timeout=600,
                    )
                    response.raise_for_status()
                    data = response.json()

                st.session_state.status = data["status"]
                st.session_state.itinerary = data.get("itinerary")
                st.rerun()

            except requests.RequestException as exc:
                st.error(f"Approval failed: {exc}")

    with col2:
        if st.button(
            "Reject itinerary",
            type="secondary",
            use_container_width=True,
        ):
            try:
                with st.spinner("Rejecting itinerary..."):
                    response = requests.post(
                        f"{API_URL}/trips/"
                        f"{st.session_state.trip_id}/approval",
                        json={"approved": False},
                        timeout=600,
                    )
                    response.raise_for_status()
                    data = response.json()

                st.session_state.status = data["status"]
                st.session_state.itinerary = data.get("itinerary")
                st.rerun()

            except requests.RequestException as exc:
                st.error(f"Rejection failed: {exc}")


# Final status
if st.session_state.status == "approved":
    st.success("Your itinerary has been approved!")

if st.session_state.status == "rejected":
    st.warning("You rejected this itinerary.")
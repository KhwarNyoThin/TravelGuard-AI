import streamlit as st

from agents.coordinator_agent import CoordinatorAgent
from pipelines import PlanningPipeline, ReplanningPipeline
from schemas import Disruption, TravelRequest, Itinerary
import time

from database.chat_storage import (
    initialize_database,
    create_chat,
    save_chat,
    load_chat,
    list_chats,
    delete_chat
)


st.set_page_config(
    page_title="TravelGuard AI",
    page_icon="✈️",
    layout="wide"
)

initialize_database()


# -----------------------------------
# Initialize application state
# -----------------------------------

defaults = {
    "travel_request": None,
    "current_itinerary": None,
    "proposed_itinerary": None,
    "proposed_request": None,
    "validation": None,
    "itinerary_history": [],
    "messages": [],
    "pending_input": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value



# -----------------------------------
# Persistent conversation management
# -----------------------------------

def save_current_chat():
    if st.session_state.messages:
        save_chat(st.session_state.chat_id, st.session_state)


def start_new_chat():
    for key, value in defaults.items():
        st.session_state[key] = [] if isinstance(value, list) else value
    st.session_state.chat_id = create_chat()
    st.query_params.pop("chat", None)


def restore_chat(chat_id):
    data = load_chat(chat_id)
    if data is None:
        return False

    # Deserialize before replacing the current session.
    restored = {
        "messages": data.get("messages", []),
        "validation": data.get("validation"),
        "pending_input": data.get("pending_input", ""),
        "itinerary_history": [
            Itinerary.model_validate(item)
            for item in (data.get("itinerary_history") or [])
        ],
    }
    for key in ("travel_request", "proposed_request"):
        restored[key] = (
            TravelRequest.model_validate(data[key]) if data.get(key) else None
        )
    for key in ("current_itinerary", "proposed_itinerary"):
        restored[key] = (
            Itinerary.model_validate(data[key]) if data.get(key) else None
        )

    start_new_chat()
    for key, value in restored.items():
        st.session_state[key] = value
    st.session_state.chat_id = chat_id
    st.query_params["chat"] = chat_id
    return True


if "chat_id" not in st.session_state:
    saved_chats = list_chats()
    requested_id = st.query_params.get("chat")
    saved_ids = {chat["chat_id"] for chat in saved_chats}
    if requested_id in saved_ids:
        restore_chat(requested_id)
    elif st.session_state.messages:
        # Preserve an existing live session when upgrading the app.
        st.session_state.chat_id = create_chat()
        save_current_chat()
        st.query_params["chat"] = st.session_state.chat_id
    elif saved_chats:
        restore_chat(saved_chats[0]["chat_id"])
    else:
        start_new_chat()


# -----------------------------------
# Display itinerary
# -----------------------------------

def display_itinerary(itinerary):

    st.subheader(itinerary.destination)

    st.caption(
        f"{itinerary.start_date} to {itinerary.end_date} | "
        f"{itinerary.number_of_travelers} traveler(s) | "
        f"Version {itinerary.version}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Budget",
        f"{itinerary.budget:.2f} {itinerary.currency}"
    )

    col2.metric(
        "Estimated Cost",
        f"{itinerary.total_estimated_cost:.2f} "
        f"{itinerary.currency}"
    )

    col3.metric(
        "Remaining Budget",
        f"{itinerary.remaining_budget:.2f} "
        f"{itinerary.currency}"
    )

    for day in itinerary.days:

        st.markdown(
            f"### Day {day.day_number} — {day.date}"
        )

        if day.title:
            st.write(day.title)

        rows = []

        for activity in day.activities:

            rows.append({
                "Start": activity.start_time.strftime("%H:%M"),
                "End": activity.end_time.strftime("%H:%M"),
                "Activity": activity.name,
                "Location": activity.location,
                "Transportation": activity.transportation or "-",
                "Cost": (
                    f"{activity.estimated_cost:.2f} "
                    f"{activity.currency}"
                )
            })

        st.dataframe(
            rows,
            width='stretch',
            hide_index=True
        )

    if itinerary.notes:
        st.info(itinerary.notes)


# -----------------------------------
# Process user request
# -----------------------------------

def process_user_input(user_input):

    # Retain information when clarification is required
    if st.session_state.pending_input:
        combined_input = (
            st.session_state.pending_input
            + "\nAdditional information: "
            + user_input
        )
    else:
        combined_input = user_input

    coordinator = CoordinatorAgent()

    start = time.perf_counter()

    response = coordinator.process_request(
        user_input=combined_input,
        current_itinerary=st.session_state.current_itinerary,
        travel_request=st.session_state.travel_request,
        chat_history=st.session_state.messages[:-1][-20:]
    )

    print(f"Coordinator time: {time.perf_counter() - start:.2f}s")


    # Clarification
    if response.intent == "clarification":

        st.session_state.pending_input = combined_input

        return response.message

    st.session_state.pending_input = ""

    # General questions
    if response.intent == "general":

        return response.message

    # Prevent replacing an unreviewed proposal
    if st.session_state.proposed_itinerary is not None:

        return (
            "Please approve or reject the current "
            "proposed itinerary first."
        )

    # Initial itinerary generation
    if response.intent == "plan_trip":

        if response.travel_request is None:
            return "Travel information is incomplete."

        pipeline = PlanningPipeline(max_attempts=2)

        start = time.perf_counter()

        result = pipeline.run(response.travel_request)

        print(f"Planning time: {time.perf_counter() - start:.2f}s")

        st.session_state.proposed_itinerary = result["itinerary"]
        st.session_state.proposed_request = response.travel_request
        st.session_state.validation = result["validation"]

        if result["success"]:
            return (
                "Your itinerary has been generated. "
                "Please review and approve it."
            )

        return (
            "An itinerary was generated, but some "
            "constraints could not be satisfied."
        )

    # Replanning
    if response.intent == "replan_trip":

        current = st.session_state.current_itinerary
        request = st.session_state.travel_request

        if current is None or request is None:
            return "Please create and approve an itinerary first."

        if response.disruption is None:
            return "Please provide more information about the change."

        disruption_request = response.disruption

        # Basic matching for affected activities
        affected_ids = []

        for day in current.days:
            for activity in day.activities:

                if activity.name.lower() in combined_input.lower():

                    affected_ids.append(activity.activity_id)

        disruption = Disruption(
            itinerary_id=current.itinerary_id,
            disruption_type=disruption_request.disruption_type,
            description=disruption_request.description,
            delay_minutes=disruption_request.delay_minutes,
            new_requirements=disruption_request.new_requirements,
            affected_activity_ids=affected_ids
        )

        pipeline = ReplanningPipeline(max_attempts=2)

        result = pipeline.run(
            request,
            current,
            disruption
        )

        st.session_state.proposed_itinerary = result["itinerary"]
        st.session_state.proposed_request = request
        st.session_state.validation = result["validation"]

        if result["success"]:
            return (
                "Your itinerary has been updated. "
                "Please review the proposed changes."
            )

        return (
            "A revised itinerary was generated, but "
            "some constraints could not be satisfied."
        )

    return "Unable to process the request."


# -----------------------------------
# Sidebar
# -----------------------------------

with st.sidebar:
    st.header("TravelGuard AI")

    if st.button("＋ New Chat", width="stretch", type="primary"):
        start_new_chat()
        st.rerun()

    st.divider()
    st.subheader("Chat History")

    chats = list_chats()
    if not chats:
        st.caption("No saved conversations yet.")

    for chat in chats:
        chat_id = chat["chat_id"]
        col1, col2 = st.columns([5, 1])

        with col1:
            if st.button(
                chat["title"],
                key=f"open_{chat_id}",
                width="stretch",
                type="primary" if chat_id == st.session_state.chat_id else "secondary"
            ):
                restore_chat(chat_id)
                st.rerun()

        with col2:
            if st.button("🗑️", key=f"delete_{chat_id}", help="Delete conversation"):
                delete_chat(chat_id)
                if chat_id == st.session_state.chat_id:
                    start_new_chat()
                st.rerun()

    st.divider()
    current = st.session_state.current_itinerary

    if current is not None:
        st.subheader("Active Itinerary")
        st.write("Destination:", current.destination)
        st.write("Version:", current.version)
        st.write("Previous versions:", len(st.session_state.itinerary_history))
        st.download_button(
            label="Download Itinerary",
            data=current.model_dump_json(indent=2),
            file_name="itinerary.json",
            mime="application/json",
            width="stretch"
        )


# -----------------------------------
# Main interface
# -----------------------------------

st.title("✈️ TravelGuard AI")

st.caption(
    "Personalized travel planning and "
    "dynamic itinerary recovery"
)

chat_tab, itinerary_tab = st.tabs([
    "Travel Assistant",
    "My Itinerary"
])


# -----------------------------------
# Chat interface
# -----------------------------------

with chat_tab:

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_input = st.chat_input(
        "Plan a trip or report a travel disruption..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        save_current_chat()
        st.query_params["chat"] = st.session_state.chat_id

        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):

            with st.spinner("Processing your request..."):

                try:
                    reply = process_user_input(user_input)

                except Exception as error:

                    print(f"Application error: {error}")

                    reply = (
                        "I'm sorry, I couldn't complete your request "
                        "this time. Please try again in a moment. "
                        "Your saved itinerary has not been replaced."
                    )

            st.write(reply)

        st.session_state.messages.append({
            "role": "assistant",
            "content": reply
        })

        save_current_chat()
        st.rerun()


# -----------------------------------
# Itinerary review and approval
# -----------------------------------

with itinerary_tab:

    proposed = st.session_state.proposed_itinerary
    current = st.session_state.current_itinerary

    if proposed is not None:

        st.header("Proposed Itinerary")

        display_itinerary(proposed)

        
        validation = st.session_state.validation

        if validation:

            for error in validation["errors"]:
                st.error(error)

            unverified_attractions = False

            for warning in validation["warnings"]:

                if warning.startswith(
                    "Attraction information unavailable:"
                ):
                    unverified_attractions = True
                else:
                    st.warning(warning)

            if unverified_attractions:
                st.caption(
                    "Some attraction details are estimated. "
                    "Please confirm opening hours and prices "
                    "before visiting."
                )

        col1, col2 = st.columns(2)

        can_approve = (
            validation is not None
            and validation["is_valid"]
        )


        with col1:

            if st.button(
                "Approve Itinerary",
                type="primary",
                disabled=not can_approve
            ):

                if current is not None:

                    previous = current.model_copy(
                        deep=True
                    )

                    previous.status = "superseded"

                    st.session_state.itinerary_history.append(
                        previous
                    )

                approved = proposed.model_copy(deep=True)
                approved.status = "approved"

                st.session_state.current_itinerary = approved

                st.session_state.travel_request = (
                    st.session_state.proposed_request
                )

                st.session_state.proposed_itinerary = None
                st.session_state.proposed_request = None
                st.session_state.validation = None

                save_current_chat()
                st.rerun()

        with col2:

            if st.button("Reject Itinerary"):

                st.session_state.proposed_itinerary = None
                st.session_state.proposed_request = None
                st.session_state.validation = None

                save_current_chat()
                st.rerun()

        st.divider()

    if current is not None:

        st.header("Current Approved Itinerary")
        display_itinerary(current)

    elif proposed is None:

        st.info(
            "No itinerary yet. Use the Travel Assistant "
            "to plan your trip."
        )

from agent.llm_agent import (
    get_llm,
    extract_event_with_llm,
    extract_time_window_with_llm,
)
from agent.calendar_tools import create_calendar_event, list_upcoming_events
import json


def main():
    llm = get_llm()

    # ---------- Create Event ----------
    user_text = "Schedule a design review with Nishanth tomorrow at 5 PM for 45 minutes."
    print(f"\n🧠 LLM interpreting: {user_text}")

    event = extract_event_with_llm(llm, user_text)
    print("🧩 Parsed Event Model:\n", event.model_dump_json(indent=2))

    response = create_calendar_event.invoke(event.model_dump_json())
    print("\n✅", response)

    # ---------- List Events ----------
    user_query = "Show my meetings this weekend."
    print(f"\n🧭 LLM interpreting: {user_query}")

    window = extract_time_window_with_llm(llm, user_query)
    print("🧭 Parsed Time Window:\n", window.model_dump_json(indent=2))

    list_response = list_upcoming_events.invoke(window.model_dump_json())
    print("\n📅 Calendar Results:\n", list_response)


if __name__ == "__main__":
    main()
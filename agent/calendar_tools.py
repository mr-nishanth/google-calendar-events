from langchain.tools import tool
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from tzlocal import get_localzone_name
from dateutil import parser as date_parser
from datetime import timedelta
from agent.models import EventModel, TimeWindowModel
import pickle, os

SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/calendar.readonly",
]

def get_timezone():
    """Return local timezone name or UTC."""
    return os.getenv("GOOGLE_TIMEZONE") or get_localzone_name() or "UTC"

def get_calendar_service():
    """Authenticate and return a Google Calendar service."""
    creds = None
    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.pkl", "wb") as token:
            pickle.dump(creds, token)
    return build("calendar", "v3", credentials=creds)

@tool("create_calendar_event", return_direct=True)
def create_calendar_event(event_json: str) -> str:
    """Create an event from validated EventModel JSON."""
    try:
        event = EventModel.model_validate_json(event_json)
    except Exception as e:
        return f"Invalid event format: {e}"

    service = get_calendar_service()
    tz = get_timezone()
    start_dt = date_parser.isoparse(event.start_time)
    end_dt = date_parser.isoparse(event.end_time)

    # Avoid duplicates (±5 min window)
    window_start = (start_dt - timedelta(minutes=5)).isoformat()
    window_end = (end_dt + timedelta(minutes=5)).isoformat()

    existing = service.events().list(
        calendarId="primary",
        timeMin=window_start,
        timeMax=window_end,
        singleEvents=True,
        orderBy="startTime",
    ).execute()

    for ev in existing.get("items", []):
        if ev.get("summary") == event.summary:
            existing_start = ev["start"].get("dateTime", ev["start"].get("date"))
            if abs((date_parser.isoparse(existing_start) - start_dt).total_seconds()) < 60:
                return f"Duplicate detected, not created: {ev.get('htmlLink')}"

    payload = {
        "summary": event.summary,
        "description": event.description or "",
        "start": {"dateTime": start_dt.isoformat(), "timeZone": tz},
        "end": {"dateTime": end_dt.isoformat(), "timeZone": tz},
    }
    created = service.events().insert(calendarId="primary", body=payload).execute()
    return f"Event created: {created.get('htmlLink')}"

@tool("list_upcoming_events", return_direct=True)
def list_upcoming_events(window_json: str) -> str:
    """List events between the given start and end times."""
    try:
        window = TimeWindowModel.model_validate_json(window_json)
    except Exception as e:
        return f"Invalid time window: {e}"

    service = get_calendar_service()

    def normalize(dt: str):
        if dt.endswith("Z"): return dt
        if "+" in dt or "-" in dt[10:]: return dt
        return dt + "Z"

    results = service.events().list(
        calendarId="primary",
        timeMin=normalize(window.start_time),
        timeMax=normalize(window.end_time),
        maxResults=20,
        singleEvents=True,
        orderBy="startTime",
    ).execute()

    events = results.get("items", [])
    if not events:
        return "No events found."

    lines = []
    for ev in events:
        start = ev["start"].get("dateTime", ev["start"].get("date"))
        lines.append(f"{start} → {ev.get('summary', 'Untitled')}")
    return "\n".join(lines)

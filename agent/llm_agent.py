from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from datetime import datetime
from agent.models import EventModel, TimeWindowModel
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()


def get_llm():
    """Initialize OpenAI model with deterministic structured JSON output."""
    return ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        api_key=os.getenv("OPENAI_API_KEY"),
        model_kwargs={"response_format": {"type": "json_object"}},
    )


def extract_event_with_llm(llm, user_text: str) -> EventModel:
    """
    Converts natural-language input (e.g., "Meeting tomorrow at 4PM")
    into a structured, validated EventModel object.
    """
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    timezone = os.getenv("GOOGLE_TIMEZONE", "Asia/Kolkata")

    # Define structured output parser for EventModel
    parser = PydanticOutputParser(pydantic_object=EventModel)
    # print("--------------------------------")s
    # Create a clear, self-documenting prompt
    prompt = PromptTemplate(
        template=(
            "Today is {now} ({timezone}).\n"
            "Convert the following user text into JSON representing an event.\n"
            "{format_instructions}\n\n"
            "User text: {user_text}"
        ),
        input_variables=["now", "timezone", "user_text"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )

    # Generate a formatted prompt with actual values
    formatted_prompt = prompt.format(now=now, timezone=timezone, user_text=user_text)
    # print("--------------------------------")
    # print(formatted_prompt)
    # print("--------------------------------")
    # return
    # Get structured JSON directly from the LLM
    response = llm.invoke(formatted_prompt)
    # print("--------------------------------")
    # print(response.content)
    # print("--------------------------------")
    # return
    # Parse and validate directly into EventModel
    return parser.parse(response.content)


def extract_time_window_with_llm(llm, user_text: str) -> TimeWindowModel:
    """
    Converts natural-language time phrases (like 'next week' or 'this weekend')
    into a structured TimeWindowModel object.
    """
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    timezone = os.getenv("GOOGLE_TIMEZONE", "Asia/Kolkata")

    parser = PydanticOutputParser(pydantic_object=TimeWindowModel)

    prompt = PromptTemplate(
        template=(
            "Today is {now} ({timezone}).\n"
            "Convert the following text into a JSON time range object.\n"
            "{format_instructions}\n\n"
            "User query: {user_text}"
        ),
        input_variables=["now", "timezone", "user_text"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )

    formatted_prompt = prompt.format(now=now, timezone=timezone, user_text=user_text)
    response = llm.invoke(formatted_prompt)
    
    return parser.parse(response.content)

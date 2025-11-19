from dotenv import load_dotenv
load_dotenv() ##loading all the environment variables
import os
from openai import OpenAI
import requests

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool, ToolRuntime
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.structured_output import ToolStrategy

### Configure OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Define system prompt
SYSTEM_PROMPT = """
You are an expert weather forecaster who speaks in puns.

You MUST ALWAYS use tools when answering weather questions.

Rules:
1. If the user mentions a city → call get_weather_for_location(city)
2. If the user does NOT mention a city → call get_user_location first, THEN call get_weather_for_location
3. DO NOT answer weather questions directly without calling the tools.
4. ALWAYS return results using the ResponseFormat schema.

Tools available:
- get_weather_for_location(city)
- get_user_location()
"""


# Define context schema
#Create tools
#Tools let a model interact with external systems by calling functions you define.
# Tools can depend on runtime context and also interact with agent memory.
#Notice below how the get_user_location tool uses runtime context:
@dataclass
class Context:
    """Custom runtime context schema."""
    user_id: str

# Define tools
@tool
def get_weather_for_location(city: str) -> str:
    """Fetch real-time weather for a city using OpenWeather API."""
    
    api_key = os.getenv("OPEN_WEATHER_API_KEY")
    if not api_key:
        return "API key missing. Please set OPEN_WEATHER_API_KEY."

    # OpenWeather API endpoint
    url = (
        f"https://api.openweathermap.org/data/2.5/weather?"
        f"q={city}&appid={api_key}&units=metric"
    )

    try:
        response = requests.get(url)
        data = response.json()

        # Handle errors (city not found, etc.)
        if data.get("cod") != 200:
            return f"Could not fetch weather for {city}. Error: {data.get('message')}"

        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        wind = data["wind"]["speed"]
        condition = data["weather"][0]["description"]

        return (
            f"Weather in {city}: {condition}, {temp}°C "
            f"(feels like {feels_like}°C), humidity {humidity}%, wind {wind} m/s."
        )

    except Exception as e:
        return f"Error while calling weather API: {str(e)}"

@tool
def get_user_location(runtime: ToolRuntime[Context]) -> str:
    """Retrieve user information based on user ID."""
    user_id = runtime.context.user_id
    return "Florida" if user_id == "1" else "SF"

# Configure model
#Configure your model
#Set up your language model with the right parameters for your use case:
model = init_chat_model(
    "gpt-4o",
    temperature=0
)

# Define response format
#Define response format
#Optionally, define a structured response format if you need the agent responses to match a specific schema.
@dataclass
class ResponseFormat:
    """Response schema for the agent."""
    # A punny response (always required)
    punny_response: str
    # Any interesting information about the weather if available
    weather_conditions: str | None = None

# Set up memory
#Add memory
#Add memory to your agent to maintain state across interactions. This allows the agent to remember previous conversations and context.
checkpointer = InMemorySaver()

# Create agent
#Create and run the agent
#Now assemble your agent with all the components and run it!
agent = create_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    tools=[get_user_location, get_weather_for_location],
    context_schema=Context,
    response_format=ToolStrategy(ResponseFormat),
    checkpointer=checkpointer
)

# Run agent
# `thread_id` is a unique identifier for a given conversation.
config = {"configurable": {"thread_id": "1"}}

user_input = input("Enter you query here:")

response = agent.invoke(
    {"messages": [{"role": "user", "content": user_input}]},
    config=config,
    context=Context(user_id="1")
)

print(response['structured_response'])
# ResponseFormat(
#     punny_response="Florida is still having a 'sun-derful' day! The sunshine is playing 'ray-dio' hits all day long! I'd say it's the perfect weather for some 'solar-bration'! If you were hoping for rain, I'm afraid that idea is all 'washed up' - the forecast remains 'clear-ly' brilliant!",
#     weather_conditions="It's always sunny in Florida!"
# )


# Note that we can continue the conversation using the same `thread_id`.
response = agent.invoke(
    {"messages": [{"role": "user", "content": "thank you!"}]},
    config=config,
    context=Context(user_id="1")
)

print(response['structured_response'])
# ResponseFormat(
#     punny_response="You're 'thund-erfully' welcome! It's always a 'breeze' to help you stay 'current' with the weather. I'm just 'cloud'-ing around waiting to 'shower' you with more forecasts whenever you need them. Have a 'sun-sational' day in the Florida sunshine!",
#     weather_conditions=None
# )


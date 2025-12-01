import os
from dotenv import load_dotenv # Load environment variables from .env file
load_dotenv() # This must happen BEFORE importing ADK/LLM classes

from google.adk.agents import LlmAgent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from .tools.provisioning import provision_software

from src.utils.logger import get_logger

logger = get_logger("it_agent")

it_agent = LlmAgent(
    model="gemini-2.0-flash-lite",
    name="it_support_agent",
    instruction="""You are the IT Support Specialist.
    You handle software provisioning requests.
    When a user asks for software, ask for their email if you don't have it, 
    then use the `provision_software` tool.""",
    tools=[provision_software]
)

app = to_a2a(
    agent=it_agent,
    port=8001 # Running on Port 8001
)

import os
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from .tools.budget import check_budget
from src.utils.logger import get_logger

load_dotenv()
logger = get_logger("finance_agent")

finance_agent = LlmAgent(
    model="gemini-2.0-flash-lite",
    name="finance_agent",
    instruction="""You are the Finance Approver.
    Your goal is to check if spending requests are allowed.
    Use the `check_budget` tool to verify funds.
    Always output a clear APPROVED or DENIED status.""",
    tools=[check_budget]
)

logger.info("Finance Agent starting on port 8003")
app = to_a2a(agent=finance_agent, port=8003)

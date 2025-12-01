import os
from dotenv import load_dotenv
load_dotenv()

from google.adk.agents import LlmAgent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.tools import AgentTool 
from .tools.calendar import book_meeting
from src.utils.logger import get_logger

logger = get_logger("nexus_orchestrator")

# --- Define Remote Specialists ---
it_specialist = RemoteA2aAgent(
    name="it_support",
    agent_card="http://127.0.0.1:8001/.well-known/agent-card.json"
)

hr_specialist = RemoteA2aAgent(
    name="hr_policy",
    agent_card="http://127.0.0.1:8002/.well-known/agent-card.json"
)

finance_specialist = RemoteA2aAgent(
    name="finance_approver",
    agent_card="http://127.0.0.1:8003/.well-known/agent-card.json"
)

# --- Define the Orchestrator ---
nexus_agent = LlmAgent(
    model="gemini-2.0-flash-lite",
    name="nexus_orchestrator",
    instruction="""You are Nexus, the Enterprise Co-pilot.
    
    YOUR PROCESS FOR SOFTWARE REQUESTS:
    1. Call `it_support` to request the software and GET THE PRICE.
    2. Call `finance_approver` to check if that price is within budget.
    3. SECURITY CHECK (Human-in-the-Loop):
       - If the price is over $100, you MUST STOP and ask the user: "This costs $[price]. Do you authorize this charge?"
       - Do NOT proceed until the user says "Yes".
    4. If approved by Finance AND User, confirm the provisioning is complete.
    
    OTHER CAPABILITIES:
    - HR Questions: Delegate to `hr_policy`.
    - Meetings: Use `book_meeting`.
    """,
    tools=[
        book_meeting, 
        AgentTool(agent=it_specialist), 
        AgentTool(agent=hr_specialist),
        AgentTool(agent=finance_specialist)
    ]
)

# Create the app
app = to_a2a(
    agent=nexus_agent,
    port=int(os.environ.get("PORT", 8080))
)

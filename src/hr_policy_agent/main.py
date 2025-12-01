import os
from dotenv import load_dotenv # Load environment variables from .env file
load_dotenv() # This must happen BEFORE importing ADK/LLM classes

from google.adk.agents import LlmAgent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from .tools.search import search_policy

# 1. Define the Agent
hr_agent = LlmAgent(
    model="gemini-2.0-flash-lite",
    name="hr_policy_agent",
    instruction="""You are the HR Policy Specialist.
    Your goal is to answer employee questions about company policies.
    ALWAYS use the `search_policy` tool to find the ground truth. 
    Do not make up policies. If the tool returns nothing, say you don't know.""",
    # 2. Register the Tool
    tools=[search_policy]
)

# 3. Expose via A2A (Web Server)
app = to_a2a(
    agent=hr_agent,
    port=8002 # Running on Port 8002
)

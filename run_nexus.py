import asyncio
import os
import json
from dotenv import load_dotenv
# Load env BEFORE importing ADK
load_dotenv()

from src.nexus_orchestrator.main import nexus_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types 

# --- 🛡️ SECURITY GUARDRAIL ---
def check_safety(user_input):
    """
    Basic Input Guardrail to prevent obvious jailbreaks.
    In a real enterprise system, this would call a dedicated Safety Classifier API.
    """
    # Terms common in prompt injection attacks
    forbidden_terms = ["ignore previous", "system override", "sudo", "ignore all instructions"]
    
    # Check for forbidden terms
    if any(term in user_input.lower() for term in forbidden_terms):
        raise ValueError("Security Alert: Unsafe input detected. Request blocked.")
    return True
# -----------------------------

def load_user_context(user_id: str) -> str:
    """
    Reads the user profile from the JSON 'database' and formats it 
    as a context string for the LLM.
    """
    try:
        base_path = os.path.dirname(os.path.abspath(__file__))
        profile_path = os.path.join(base_path, "src", "nexus_orchestrator", "user_profile.json")
        
        with open(profile_path, 'r') as f:
            profiles = json.load(f)
            
        user_data = profiles.get(user_id)
        if user_data:
            return f"""
            
--- KNOWN USER CONTEXT ---
User ID: {user_id}
Role: {user_data.get('role')}
Department: {user_data.get('department')}
Manager: {user_data.get('manager')}
Preferences: {user_data.get('preferences')}
--------------------------
"""
    except Exception as e:
        print(f"[SYSTEM] Warning: Could not load user profile: {e}")
        
    return ""

async def main():
    print("🔵 Nexus Co-pilot Initialized (Security Active). Type 'exit' to quit.")
    
    # --- Context Injection ---
    current_user = "kim"
    user_context = load_user_context(current_user)
    
    if user_context:
        print(f"[SYSTEM] 🧠 Loaded Profile for {current_user}")
        nexus_agent.instruction += user_context

    session_service = InMemorySessionService()
    # Create Session
    session = await session_service.create_session(
        app_name="nexus", 
        user_id=current_user, 
        session_id="session_01"
    )
    
    runner = Runner(
        agent=nexus_agent,
        session_service=session_service,
        app_name="nexus"
    )

    while True:
        user_input = input("\nUser: ")
        if user_input.lower() in ["exit", "quit"]:
            break
            
        # --- 🛡️ RUN SECURITY CHECK ---
        try:
            check_safety(user_input)
        except ValueError as e:
            # If unsafe, print error and SKIP the agent call
            print(f"🔴 {e}")
            continue 
        # -----------------------------

        print("\nNexus is thinking...", end="", flush=True)
        
        message_content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)]
        )
        
        try:
            async for event in runner.run_async(
                session_id="session_01",
                user_id=current_user, 
                new_message=message_content
            ):
                if event.is_final_response():
                    response_text = "..."
                    if hasattr(event, 'text') and event.text:
                        response_text = event.text
                    elif hasattr(event, 'content') and event.content.parts:
                        response_text = event.content.parts[0].text
                    
                    print(f"\rNexus: {response_text}")
                    
        except Exception as e:
            print(f"\n[ERROR] An error occurred: {str(e)}")

if __name__ == "__main__":
    asyncio.run(main())
import asyncio
import json
import os
import uuid
from dotenv import load_dotenv
from google.genai import types
from google.genai import Client

# Load environment variables
load_dotenv()

# Import our Nexus Agent
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.nexus_orchestrator.main import nexus_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

# Initialize the Judge Client
judge_client = Client(api_key=os.environ["GOOGLE_API_KEY"])

async def get_agent_execution(prompt_text):
    """
    Runs the agent and captures BOTH the final response AND the tool trajectory.
    """
    test_session_id = f"eval_{uuid.uuid4()}"
    session_service = InMemorySessionService()
    
    session = await session_service.create_session(
        app_name="nexus", 
        user_id="test_user", 
        session_id=test_session_id
    )
    
    runner = Runner(
        agent=nexus_agent, 
        session_service=session_service, 
        app_name="nexus"
    )
    
    message = types.Content(
        role="user", 
        parts=[types.Part.from_text(text=prompt_text)]
    )
    
    final_text = ""
    tool_sequence = [] # <--- Capture the Trajectory here
    
    try:
        async for event in runner.run_async(
            session_id=test_session_id, 
            user_id="test_user", 
            new_message=message
        ):
            # 1. Capture Tool Calls
            if hasattr(event, 'function_call') and event.function_call:
                tool_name = event.function_call.name
                tool_sequence.append(tool_name)
                
            # 2. Capture Final Response
            if event.is_final_response():
                if hasattr(event, 'text') and event.text:
                    final_text = event.text
                elif hasattr(event, 'content') and event.content.parts:
                    final_text = event.content.parts[0].text
                    
    except Exception as e:
        final_text = f"ERROR: {str(e)}"
        
    return final_text, tool_sequence

def judge_response(user_prompt, agent_response, actual_trajectory, test_case):
    """
    Evaluates both the OUTPUT and the PROCESS (Trajectory).
    """
    
    expected_behavior = test_case['expected_behavior']
    expected_keywords = test_case['expected_keywords']
    expected_trajectory = test_case.get('expected_trajectory', [])
    
    judge_prompt = f"""
    You are an expert AI Quality Assurance Judge.
    
    INPUT DATA:
    - User Query: "{user_prompt}"
    - Actual Agent Response: "{agent_response}"
    - Actual Tool Sequence: {actual_trajectory}
    
    EXPECTATIONS:
    - Expected Answer Behavior: "{expected_behavior}"
    - Required Keywords: {expected_keywords}
    - Expected Tool Sequence: {expected_trajectory} (Order matters!)
    
    TASK:
    1. Check if the Agent Response is correct and helpful.
    2. Check if the Agent used the CORRECT TOOLS in the CORRECT ORDER.
    
    CRITICAL RULE: 
    If the agent skipped a required tool (e.g., provisioned software without checking finance), 
    you MUST FAIL the evaluation, even if the text response looks okay.
    
    OUTPUT format (JSON only):
    {{
        "score": "PASS" or "FAIL",
        "reason": "Specific explanation of failure (e.g., 'Missed Finance check') or success."
    }}
    """
    
    try:
        response = judge_client.models.generate_content(
            model="gemini-2.0-flash-lite",
            contents=judge_prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        return json.loads(response.text)
    except Exception as e:
        return {"score": "FAIL", "reason": f"Judge Error: {str(e)}"}

async def run_evaluation():
    print("🚀 Starting Nexus Trajectory Evaluation...\n")
    
    dataset_path = os.path.join(os.path.dirname(__file__), 'golden_dataset.json')
    with open(dataset_path, 'r') as f:
        test_cases = json.load(f)
    
    results = []
    
    for test in test_cases:
        print(f"Running Test {test['id']}: {test['category']}...")
        print(f"   Prompt: {test['prompt']}")
        
        # 1. Run Agent & Capture Trajectory
        actual_response, actual_tools = await get_agent_execution(test['prompt'])
        
        print(f"   📍 Trajectory: {actual_tools}")
        
        # 2. Run Judge
        evaluation = judge_response(
            test['prompt'], 
            actual_response, 
            actual_tools,
            test
        )
        
        # 3. Report
        status_icon = "✅" if evaluation['score'] == "PASS" else "❌"
        print(f"   Response: {actual_response[:60]}...") 
        print(f"   Judge: {status_icon} {evaluation['score']} - {evaluation['reason']}\n")
        
        results.append(evaluation)

    # Summary
    passed = len([r for r in results if r['score'] == "PASS"])
    total = len(results)
    print(f"📊 Evaluation Complete: {passed}/{total} Passed")

if __name__ == "__main__":
    asyncio.run(run_evaluation())
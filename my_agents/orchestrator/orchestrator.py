from config import client, MODEL, messages
from prompts import ORCHESTRATOR_PROMPT
from .tools import ORCHESTRATOR_TOOLS
from utils.chat import safe_parse
from ..planner.planner_agent import run_planner
from ..coding.coding import run_agent

def orchestrator():
    prompt_formatted = ORCHESTRATOR_PROMPT.format(agent_descriptions=AGENT_DESCRIPTIONS, tool_descriptions=ORCHESTRATOR_TOOLS)
    messages.append({"role" : "system", "content" :prompt_formatted})
    while True:
        user_query = input("Enter query")
        print()
        formatted_query = {"role":"user","content" : user_query }
        messages.append(formatted_query)
        while True:
            response = client.chat.completions.create(
            model=MODEL,
            messages=messages,            
            )
            if "FINAL_OUTPUT" in (response.choices[0].message.content or "FINAL_OUTPUT"):
                print(response.choices[0].message.content)
                break
            parsed_response = safe_parse(response.choices[0].message.content)
            if parsed_response is None:
                print("Orchestrator response broke")
                print("response broken is ", response.choices[0].message.content)
                break
            agent_name = parsed_response["route"][0]["agent_name"]
            if agent_name == "planner_agent":
                print("Calling planner agent")
                planner_response = run_planner(f"user query : {user_query}, final input : {parsed_response["route"][0]["input"]}, reason : {parsed_response["route"][0]["reason"]}")
                print("planner response", planner_response)
                messages.append({"role" : "assistant", "content" : planner_response.get("answer", "")})
            elif agent_name == "coding_agent":
                print("Calling coding agent")
                coding_agent_response = run_agent(f"user query : {user_query}, final input : {parsed_response["route"][0]["input"]}, reason : {parsed_response["route"][0]["reason"]}")
                print("coding_agent_response response", coding_agent_response)
                messages.append({"role" : "assistant", "content" : coding_agent_response.get("answer", "")})
            else:
                print(response.choices[0].message.content)
                break
        



AGENT_DESCRIPTIONS= {
    "coding_agent": { "desc": "Experienced in python programming, can read, write, list files as well as run python commands"},
    "planner_agent": { "desc": """Experienced in planning, returns multi step plans in format
                      {
    "task_name" : "",
    "active" : False,
    "desc" : "",
    "subtasks" : [{
        "id" : "",
        "name" : "",
        "status" : "ACTIVE"
    }]
}"""},
}
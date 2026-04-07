from config import client, MODEL, messages
from prompts.orchestrator import ORCHESTRATOR_PROMPT
from utils.chat import safe_parse

def orchestrator():
    prompt_formatted = ORCHESTRATOR_PROMPT.format(agent_descriptions=AGENT_DESCRIPTIONS)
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
            parsed_response = safe_parse(response.choices[0].message.content)
            if parsed_response is None:
                break
            agent_name = parsed_response["route"][0]["agent_name"]
            if agent_name is "planner_agent":
                    
            elif agent_name is "coding_agent":
            
            else:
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
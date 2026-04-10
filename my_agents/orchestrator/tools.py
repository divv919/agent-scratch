from openai.types.chat import ChatCompletionToolParam
from config import plan


def view_plan():
    return plan

def toggle_plan_active():
    plan["active"] = not plan.get("active", False)
    return {"status": "success", "active": plan["active"]}

ORCHESTRATOR_TOOLS = {

    "view_plan" : {"fn" : view_plan, "desc" : "view_plan() - view the current plan"},
    "toggle_plan_active" : {"fn" : toggle_plan_active, "desc" : "toggle_plan_active() - toggle whether the current plan is marked active"}
}

   
ORCHESTRATOR_TOOLS_DEFINITION : list[ChatCompletionToolParam] = [
       {
        "type" : "function",
        "function" : {
            "name" : "view_plan",
            "description" : "View current plan",            
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "toggle_plan_active",
            "description" : "Toggle whether the current plan is marked active",
        }
    },
    
]
from config import plan
from openai.types.chat import ChatCompletionToolParam


def create_plan(task_name : str, desc : str, subtasks : list):
    plan = {
        "task_name" : task_name,
        "active" : False,
        "desc" : desc,
        "subtasks" :subtasks
        }
    return plan
    
def update_subtask_status(id : str, toggle_active : bool):
    for subtask in plan["subtasks"]:
        if subtask["id"] == id:
            subtask["status"] == "DONE" if toggle_active else "PENDING"
            return "Success"
        return "Failure"

def toggle_plan_active():
    plan["active"] = True

def edit_plan(task_name : str, desc : str, subtasks : list):
    plan = {
            "task_name" : task_name,
            "active" : False,
            "desc" : desc,
            "subtasks" :subtasks
            }
    return plan

def view_plan():
    return plan

PLANNER_TOOLS = {
    "create_plan": {"fn": create_plan, "desc": "create_plan(task_name : str, desc : str, subtasks : list) — Create a plan according to query."},

    "update_subtask_status": {"fn": update_subtask_status, "desc": 'update_subtask_status(id : str, toggle_active : bool) — Toggle a specific subtasks completion status.'},
    "toggle_plan_active": {"fn": toggle_plan_active, "desc": "toggle_plan_active() — Toggle a complete plans completion status."},
    "edit_plan": {"fn": edit_plan, "desc": "edit_plan(task_name : str, desc : str, subtasks : list) — Edit an existing plan."},
    "view_plan" : {"fn" : view_plan, "desc" : "view_plan() - view the current plan"}
}

   
PLANNER_TOOLS_DEFINITIONS : list[ChatCompletionToolParam] = [
    {
        "type" : "function",
        "function" : {
            "name" : "create_plan",
            "description" : "Create a plan",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "task_name" : { "type" : "string"},
                    "desc" : { "type" : "string"},
                    "subtasks" : { "type" : "array"}
                },
                "required": ["task_name", "desc", "subtasks"],
                "additionalProperties": False,
            }
            
        }
    },
       {
        "type" : "function",
        "function" : {
            "name" : "update_subtask_status",
            "description" : "Update subtask status",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "id" : { "type" : "string"},
                    "toggle_active" : { "type" : "boolean"},
                },
                "required": ["id", "toggle_active"],
                "additionalProperties": False,
            }
            
        }
    },
     {
        "type" : "function",
        "function" : {
            "name" : "edit_plan",
            "description" : "Edit an existing plan",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "task_name" : { "type" : "string"},
                    "desc" : { "type" : "string"},
                    "subtasks" : { "type" : "array"}
                },
                "required": ["task_name", "desc", "subtasks"],
                "additionalProperties": False,
            }
            
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "toggle_plan_active",
            "description" : "Toggle if a plan is active or not",            
        }
    },

    {
        "type" : "function",
        "function" : {
            "name" : "view_plan",
            "description" : "View current plan",            
        }
    },
    
]
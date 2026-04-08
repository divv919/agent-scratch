import json, os , subprocess
from openai.types.chat import ChatCompletionToolParam
from config import plan

def read_file(path : str):
    try:
        with open(path,"r") as f:
            content = f.read()
        return json.dumps({"path" : path, "content" : content[:3000], "truncated" : len(content) > 3000})
    except Exception as e:
        return json.dumps({"error" : str(e)})

def write_file(path : str, content : str):
    try:
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(path, "w") as f:
            f.write(content)
        return json.dumps({"status" : "success"}) 
    except Exception as e:
        return json.dumps({"error" : str(e)})

def list_files(path="."):
    try:
        items=sorted(os.listdir(path))
        return json.dumps({ "path" : path, "files" : items[:50]})
    except Exception as e:
        return json.dumps({"error": e})

def run_python(code : str):
    try:
        result= subprocess.run(["py", "-c", code],capture_output=True , text=True, timeout=15)  
        return json.dumps({
             "stdout": result.stdout[:2000] if result.stdout else "",
            "stderr": result.stderr[:2000] if result.stderr else "",
            "exit_code": result.returncode,
        })
    except subprocess.TimeoutExpired:
        return json.dumps({"error" : "Timed out"})
    except Exception as e:
        return json.dumps({"error" : e})

def calculate_math(expression):
    """Safely evaluate a math expression."""
    try:
        allowed = set("0123456789+-*/.() eE")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": f"Invalid characters in: {expression}"})
        result = eval(expression)
        return json.dumps({"expression": expression, "result": round(result, 6)})
    except Exception as e:
        return json.dumps({"error": str(e)})

def view_plan():
    return plan

def toggle_plan_active():
    plan["active"] = not plan.get("active", False)
    return json.dumps({"status": "success", "active": plan["active"]})

CODING_TOOLS = {
    "read_file": {"fn": read_file, "desc": "read_file(path: str) — Read a file and return its contents."},
    "write_file": {"fn": write_file, "desc": 'write_file(path: str, content: str) — Write content to a file.'},
    "run_python": {"fn": run_python, "desc": "run_python(code: str) — Execute Python code. Returns stdout/stderr."},
    "list_files": {"fn": list_files, "desc": "list_files(path: str) — List files in a directory."},
    "calculate": {"fn": calculate_math, "desc": "calculate(expression: str) — Evaluate a math expression."},
    "view_plan" : {"fn" : view_plan, "desc" : "view_plan() - view the current plan"},
    "toggle_plan_active" : {"fn" : toggle_plan_active, "desc" : "toggle_plan_active() - toggle whether the current plan is marked active"}

}


# Coding Tool Definitions

CODING_TOOLS_DEFINITIONS: list[ChatCompletionToolParam] = [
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
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a file and return its contents.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                },
                "required": ["path"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_python",
            "description": "Execute Python code. Returns stdout/stderr.",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {"type": "string"},
                },
                "required": ["code"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files in a directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                },
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a math expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string"},
                },
                "required": ["expression"],
                "additionalProperties": False,
            },
        },
    },
]

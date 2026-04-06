from openai import OpenAI
from openai.types.chat import ChatCompletionToolParam
from dotenv import  load_dotenv
import os , json, subprocess

load_dotenv()

api_key = os.environ.get("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

MODEL = "openrouter/free"

tool_descriptions={

}

SYSTEM_PROMPT = """You are a coding agent. You write, run, and debug Python code to solve tasks.

Available tools:
{tool_descriptions}

## Rules
- Use function tools directly when needed.
- After writing code to a file, always run_python to TEST it.
- If a test fails, read the error, fix the code, try again.
- Verify your work before giving FINAL_ANSWER.
- Return only the final answer in normal text when done.

"""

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

        
CODE_TOOLS = {
    "read_file": {"fn": read_file, "desc": "read_file(path: str) — Read a file and return its contents."},
    "write_file": {"fn": write_file, "desc": 'write_file(path: str, content: str) — Write content to a file.'},
    "run_python": {"fn": run_python, "desc": "run_python(code: str) — Execute Python code. Returns stdout/stderr."},
    "list_files": {"fn": list_files, "desc": "list_files(path: str) — List files in a directory."},
    "calculate": {"fn": calculate_math, "desc": "calculate(expression: str) — Evaluate a math expression."},
}

OPENAI_TOOLS: list[ChatCompletionToolParam] = [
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

MAX_ITERATIONS = 5

def run_agent(user_query):
    tool_desc = "\n".join(f"- {t['desc']}" for t in CODE_TOOLS.values())
    system = SYSTEM_PROMPT.format(tool_descriptions=tool_desc)

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_query},
    ]

    for i in range(MAX_ITERATIONS):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=OPENAI_TOOLS,
            tool_choice="auto",
        )
        msg = response.choices[0].message
        text = msg.content

        if msg.tool_calls and len(msg.tool_calls) > 0:
            assistant_tool_calls = []
            for tc in msg.tool_calls:
                if tc.type == "function":
                    assistant_tool_calls.append(
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments or "{}",
                            },
                        }
                    )

            messages.append(
                {
                    "role": "assistant",
                    "content": text or "",
                    "tool_calls": assistant_tool_calls,
                }
            )

            for tc in msg.tool_calls:
                if tc.type != "function":
                    result = json.dumps({"error": f"Unsupported tool type: {tc.type}"})
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": result,
                        }
                    )
                    continue

                fn_name = tc.function.name
                raw_args = tc.function.arguments or "{}"
                try:
                    fn_args = json.loads(raw_args)
                    if not isinstance(fn_args, dict):
                        fn_args = {}
                except json.JSONDecodeError:
                    fn_args = {}

                if fn_name in CODE_TOOLS:
                    try:
                        result = CODE_TOOLS[fn_name]["fn"](**fn_args)
                    except TypeError as e:
                        result = json.dumps({"error": f"Invalid arguments for {fn_name}: {str(e)}"})
                else:
                    result = json.dumps({"error": f"Unknown tool: {fn_name}"})

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result,
                    }
                )

            continue

        if text:
            return {"answer": text, "iterations": i + 1}

        messages.append({"role": "assistant", "content": "No content returned."})

    return {"answer": "Max iterations reached", "iterations": MAX_ITERATIONS}


def main():
    result = run_agent("Create a python file which on running asks for user input and checks if it is a prime number or not")
    print("result is" , result)

if __name__ == "__main__":
    main()
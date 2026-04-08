from prompts.planner import PLANNER_PROMPT
from .tools import PLANNER_TOOLS,PLANNER_TOOLS_DEFINITIONS
from config import client, MODEL, plan
from openai.types.chat import ChatCompletionMessageParam
import json



def run_planner(query : str):
    formatted_prompt = PLANNER_PROMPT.format(tool_descriptions=PLANNER_PROMPT)
    localMessages : list[ChatCompletionMessageParam] = [{"role" : "system" , "content" : formatted_prompt}, {"role" : "user" , "content" : query}]
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=localMessages,
            stream=True,
            tool_choice="auto",
            tools=PLANNER_TOOLS_DEFINITIONS
        )
        full_content = ""
        tool_calls = {}
        print("planner response is :")
        for chunk in response:
            delta = chunk.choices[0].delta
            if delta.content:
                print(delta.content, end="", flush=True)
                full_content += delta.content
            if delta.tool_calls:
                for tc in delta.tool_calls:
                    idx = tc.index
                    if idx not in tool_calls:
                        tool_calls[idx] = {
                            "type" : "function",
                            "id" : "",
                            "function" : {
                                "name" : "",
                                "arguments" : ""
                            }
                        }
                    if tc.id:
                        tool_calls[idx]["id"] = tc.id
                    if tc.function:
                        if tc.function.name:
                            tool_calls[idx]["function"]["name"] = tc.function.name
                        if tc.function.arguments:
                            tool_calls[idx]["function"]["arguments"] += tc.function.arguments

        print()

        msg = {"content" : full_content, "tool_calls" : list(tool_calls.values())}
        text = msg["content"]
        if msg["tool_calls"] and len(msg["tool_calls"]) > 0:
            localMessages.append({
                "role"  : "assistant",
                "content" : text,
                "tool_calls" : msg["tool_calls"]
            })
        
            for tc in msg["tool_calls"]:
                tc_type = tc.get("type")
                tc_id = tc.get("id", "")
                tc_function = tc.get("function") or {}
                if not isinstance(tc_function, dict):
                    tc_function = {}

                print("calling tool" , tc_function.get("name", ""))
                if tc_type != "function":
                    result = json.dumps({"error": f"Unsupported tool type: {tc_type}"})
                    localMessages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc_id,
                            "content": result,
                        }
                    )
                    continue

                fn_name = tc_function.get("name", "")
                raw_args = tc_function.get("arguments", "{}") or "{}"
                print("function called", fn_name, "with args", raw_args)

                try:
                    fn_args = json.loads(raw_args)
                    if not isinstance(fn_args, dict):
                        fn_args={}
                except json.JSONDecodeError:
                    fn_args = {}

                if fn_name in PLANNER_TOOLS:
                    try:
                        result = PLANNER_TOOLS[fn_name]["fn"](**fn_args)
                    except TypeError as e:
                        result = json.dumps({"error" : f"Invalid args for {fn_name} : {str(e)}"})
                else:
                    result = json.dumps({"error": f"Unknown tool: {fn_name}"})

                if not isinstance(result, str):
                    result = json.dumps(result, default=str)
                
                print("result of tool call", result)
                
                localMessages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc_id,
                        "content": result,
                    }
                )

            print("continuing")
            continue
    
        if text:
            return {"answer"  : text}




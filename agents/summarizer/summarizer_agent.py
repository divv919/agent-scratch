from prompts.summarizer import SUMMARIZER_PROMPT

def summary_agent(messages):
    messages.append({"role" : "system", "content" : SUMMARIZATION_PROMPT})
    system_prompt = messages[0]["content"]
    response = client.chat.completions.create(
        messages=messages[1:],
        model=MODEL,
    )
    msg = response.choices[0].message.content
    print("summary is", msg)
    messages = [{"role" : "system", "content" : system_prompt},{"role" : "summary","content" : msg}]
    return messages
    



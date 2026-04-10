from openai import AsyncOpenAI
from dotenv import  load_dotenv
import os
from agents import Agent, Runner, OpenAIProvider, RunConfig, set_tracing_disabled
from playwright.sync_api import sync_playwright
# MODEL = "openrouter/free"
MODEL="openai/gpt-4o-mini"

from typing import Any, cast
import asyncio

load_dotenv()

api_key = os.environ.get("OPENROUTER_API_KEY")

client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)



run_config = RunConfig(
    model_provider=OpenAIProvider(openai_client=client, use_responses=True)
)

set_tracing_disabled(True)
browser = sync_playwright().start().chromium.launch(headless=False)

page =  browser.new_page()
page.goto("https://google.com")
page.get_by_role("combobox").fill("Hello world")


# @function_tool
# def open_url(url: str):
#     page.goto(url)
#     return "Opened"

# @function_tool
# def search_google(query: str):
#     page.goto("https://google.com")
#     page.fill("input[name='q']", query)
#     page.press("input[name='q']", "Enter")
#     return "Searched"

agent = Agent(
    name="Browser Agent",
    model=MODEL,
)

input_data = cast(
    list[Any],
    [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Describe this image"},
                {
                    "type": "image_url",
                    "image_url": {"url": "https://picsum.photos/200"},
                },
            ],
        }
    ],
)

async def main():
    response = await Runner.run(agent, input_data, run_config=run_config)
    print(response.final_output)

# asyncio.run(main())

# response = Runner.run_sync(agent, "Find top startup ideas on YouTube")

# print(response.final_output)
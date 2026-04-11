from openai import AsyncOpenAI
from openai.types.responses import ToolParam
from dotenv import load_dotenv
import os
import logging
from playwright.async_api import async_playwright
import base64
from dataclasses import dataclass
from typing import Any
import asyncio
import json
from typing import cast


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)

load_dotenv()

api_key = os.environ.get("OPENROUTER_API_KEY")

client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

MODEL = "openai/gpt-4o-mini"


@dataclass
class Browser:
    playwright: Any
    browser: Any
    page: Any

    async def launch_browser(self):
        logger.info("Browser.launch_browser called")
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=False, channel="chrome")
        logger.info("Browser launched successfully")
        return self.browser

    async def create_page(self):
        logger.info("Browser.create_page called")
        if self.browser is None:
            raise RuntimeError("Browser is not launched. Call launch_browser() first.")
        self.page = await self.browser.new_page()
        logger.info("New page created")
        return self.page

    async def close(self):
        logger.info("Browser.close called")
        if self.browser is not None:
            await self.browser.close()
            logger.info("Browser instance closed")
        if self.playwright is not None:
            await self.playwright.stop()
            logger.info("Playwright stopped")






def encode_image(path: str):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


# Tool definitions for OpenAI API
TOOLS = cast( list[ToolParam],  [
    {
        "type": "function",
         "name": "open_url",
            "description": "Opens the given URL in the browser.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "The URL to open"}
                },
                "required": ["url"]
            }
    },
    {
        "type": "function",
       "name": "search_google",
            "description": "Searches the given query on Google.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The search query"}
                },
                "required": ["query"]
            }
    },
    {
        "type": "function",
        "name": "click",
            "description": "Clicks at the given coordinates on the page.",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {"type": "integer", "description": "X coordinate"},
                    "y": {"type": "integer", "description": "Y coordinate"}
                },
                "required": ["x", "y"]
            }
    },
    {
        "type": "function",
         "name": "dbl_click",
            "description": "Double-clicks at the given coordinates on the page.",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {"type": "integer", "description": "X coordinate"},
                    "y": {"type": "integer", "description": "Y coordinate"}
                },
                "required": ["x", "y"]
            }
    },
    {
        "type": "function",
        "name": "wheel",
            "description": "Scrolls the page by the given deltas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "delta_x": {"type": "integer", "description": "Horizontal scroll delta"},
                    "delta_y": {"type": "integer", "description": "Vertical scroll delta"}
                },
                "required": ["delta_x", "delta_y"]
            }
    },
    {
        "type": "function",
        "name": "keyboard_press",
            "description": "Presses the given key on the keyboard. Examples: F1-F12, Digit0-Digit9, KeyA-KeyZ, Enter, Escape, ArrowUp, ArrowDown, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "The key to press"}
                },
                "required": ["key"]
            }
    },
    {
        "type": "function",
        "name": "locator_all",
            "description": "Returns a list of elements matching the CSS selector with their attributes.",
            "parameters": {
                "type": "object",
                "properties": {
                    "selector": {"type": "string", "description": "CSS selector to find elements"}
                },
                "required": ["selector"]
            }
    },
    {
        "type": "function",
        "name": "locator_click",
            "description": "Clicks the element matching the CSS selector.",
            "parameters": {
                "type": "object",
                "properties": {
                    "selector": {"type": "string", "description": "CSS selector for the element to click"}
                },
                "required": ["selector"]
            }
    },
    {
        "type": "function",
        "name": "fill_by_selector",
            "description": "Fills the input element matching the CSS selector with the given text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "selector": {"type": "string", "description": "CSS selector for the input element"},
                    "text": {"type": "string", "description": "Text to fill in"}
                },
                "required": ["selector", "text"]
            }
    },
    {
        "type": "function",
        "name": "screenshot",
            "description": "Takes a screenshot of the current page and returns it as a base64-encoded image.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
    }
])


async def main():
    logger.info("main called")
    browser_instance = Browser(None, None, None)

    await browser_instance.launch_browser()
    page = await browser_instance.create_page()

    # Tool handler functions
    async def open_url(url: str):
        logger.info("open_url called | url=%s", url)
        await page.goto(url)
        logger.info("open_url completed")
        return "Opened"

    async def search_google(query: str):
        logger.info("search_google called | query=%s", query)
        await page.goto("https://google.com")
        search_box = page.get_by_role("combobox")
        await search_box.fill(query)
        await search_box.press("Enter")
        logger.info("search_google completed")
        return "Searched"

    async def click(x: int, y: int):
        logger.info("click called | x=%s y=%s", x, y)
        await page.mouse.click(x, y)
        logger.info("click completed")
        return "Clicked"

    async def dbl_click(x: int, y: int):
        logger.info("dbl_click called | x=%s y=%s", x, y)
        await page.mouse.dblclick(x, y)
        logger.info("dbl_click completed")
        return "Double-clicked"

    async def wheel(delta_x: int, delta_y: int):
        logger.info("wheel called | delta_x=%s delta_y=%s", delta_x, delta_y)
        await page.mouse.wheel(delta_x, delta_y)
        logger.info("wheel completed")
        return "Scrolled"

    async def keyboard_press(key: str):
        logger.info("keyboard_press called | key=%s", key)
        await page.keyboard.press(key)
        logger.info("keyboard_press completed")
        return "Key Pressed"

    async def locator_all(selector: str):
        logger.info("locator_all called | selector=%s", selector)
        elements = await page.locator(selector).all()
        results = []
        for loc in elements:
            results.append({
                "tag": await loc.evaluate("el => el.tagName"),
                "type": await loc.get_attribute("type"),
                "name": await loc.get_attribute("name"),
                "id": await loc.get_attribute("id"),
                "placeholder": await loc.get_attribute("placeholder"),
                "text": await loc.inner_text(),
                "role": await loc.get_attribute("role")
            })
        logger.info("locator_all completed | count=%s", len(results))
        return json.dumps(results)

    async def locator_click(selector: str):
        logger.info("locator_click called | selector=%s", selector)
        await page.locator(selector).click()
        logger.info("locator_click completed")
        return "Clicked"

    async def fill_by_selector(selector: str, text: str):
        logger.info("fill_by_selector called | selector=%s", selector)
        await page.fill(selector, text)
        logger.info("fill_by_selector completed")
        return "Filled"

    async def screenshot():
        logger.info("screenshot called")
        path = "screenshot.png"
        await page.screenshot(path=path)
        logger.info("screenshot completed | path=%s", path)
        encoded_image = encode_image(path)
        logger.info("Image encoded successfully")
        return [{
            "type" : "input_image",
            "detail" : "low",
            "image_ur;" : f"data:image/png;base64,{encoded_image}"
        }]

    # Map function names to implementations
    tool_functions = {
        "open_url": open_url,
        "search_google": search_google,
        "click": click,
        "dbl_click": dbl_click,
        "wheel": wheel,
        "keyboard_press": keyboard_press,
        "locator_all": locator_all,
        "locator_click": locator_click,
        "fill_by_selector": fill_by_selector,
        "screenshot": screenshot,
    }

    # System prompt
    system_prompt = """
    You are an assistant for automating web browsers using Playwright. You have access to tools to:
    - Navigate URLs
    - Search Google
    - Click elements by coordinates or selectors
    - Scroll and interact with keyboard
    - Find and fill form elements
    - Take screenshots to see the current state

    Always be specific with selectors. If you need to interact with invisible elements, scroll first.
    When you take a screenshot, analyze it to understand the page state before proceeding.
    """

    # Conversation history
    input_data: list[Any] = [
        {"role": "system", "content": system_prompt}
    ]

    # Main conversation loop
    while True:
        user_query = input("Enter your query: ")
        logger.info("User query received: %s", user_query)
        input_data.append({"role": "user", "content": user_query})

        # Agentic loop
        while True:
            logger.info("Calling OpenAI API")
            response = await client.responses.create(
                model=MODEL,
                input=input_data,
                tools=TOOLS
            )
            
            finish_reason = response.output_text
            
            logger.info("OpenAI API response received | finish_reason=%s", finish_reason)

            # Add assistant response to history
            input_data += response.output
            had_tool_calls = False
            for item in response.output:
                if item.type == "function_call":
                    had_tool_calls = True
                    try:
                        raw_args = item.arguments or "{}"
                        argz = json.loads(raw_args)
                        logger.info("Executing tool: %s | args=%s", item.name, argz)
                        result = await tool_functions[item.name](**argz)
                        logger.info("Tool %s completed | result_len=%s", item.name, result)
                        input_data.append({
                            "type" : "function_call_output",
                            "call_id" : item.call_id,
                            "output" : result
                        })
                    except ValueError as ve:
                        logger.error("Tool %s failed %s", item.name, str(ve))
                        input_data.append({
                            "type" : "toofunction_call_outputl",
                            "call_id" : item.call_id,
                            "output" : str(ve)
                        })
        
                        logger.info("Tool results added to messages")

            if had_tool_calls:
                print("Final response is", response.output_text)
                break

if __name__ == "__main__":
    asyncio.run(main())
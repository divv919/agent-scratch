from dotenv import  load_dotenv
from openai import OpenAI
import os

MODEL = "openrouter/free"


load_dotenv()

api_key = os.environ.get("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)


messages=[]

plan={
    # "task_name" : "",
    # "active" : False,
    # "desc" : "",
    # "subtasks" : [{
    #     "id" : "",
    #     "name" : "",
    #     "status" : "INACTIVE"
    # }]
}

MAX_ITERATIONS = 10
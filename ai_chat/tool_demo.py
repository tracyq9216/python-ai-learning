from dotenv import load_dotenv
from openai import OpenAI
import json

load_dotenv(override=True)
client = OpenAI()

tools = [
    {
        "type": "function",
        "name": "get_weather",
        "description": "Get today's weather for a city.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string"},
            },
            "required": ["city"],
        },
    }
]

def get_weather(city):
    return f"{city}:rainy,8 C"

messages=[
    {"role":"user","content":"Do I need a umbrella in New York today?"}
]

response=client.responses.create(
    model="gpt-6-luna",
    input=messages,
    tools=tools,
)

messages+=response.output

for item in response.output:
    if item.type=="function_call":
        args=json.loads(item.arguments)
        result=get_weather(args["city"])
        print("Tool result:",result)
        messages.append(
            {
                "type":"function_call_output",
                "call_id":item.call_id,
                "output":result,
            }
        )

final=client.responses.create(
    model="gpt-6-luna",
    input=messages,
    tools=tools,
)
print(final.output_text)
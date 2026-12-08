from datetime import date
import requests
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
    },
    {
        "type":"function",
        "name":"get_today",
        "description":"Get today's date.",
        "parameters":{"type":"object","properties":{}}
    },
]

def get_weather(city):
    url = f"https://wttr.in/{city}?format=%C+%t"
    reply = requests.get(url, timeout=10)
    return f"{city}: {reply.text}"

def get_today():
    return str(date.today())

while True:
    question=input("You:")
    if question=="quit":
        break

    messages=[{"role":"user","content":question}]

    response=client.responses.create(
        model="gpt-6-luna",
        input=messages,
        tools=tools,
    )

    messages+=response.output

    for item in response.output:
        if item.type=="function_call":
            if item.name == "get_weather":
                args = json.loads(item.arguments)
                result = get_weather(args["city"])
            elif item.name == "get_today":
                result = get_today()
            print("Tool result:", result)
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
    print("AI:",final.output_text)
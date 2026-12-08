import time
import openai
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
    for attempt in range(3):
        try:
            reply = requests.get(url, timeout=10)
            reply.raise_for_status()
        except requests.RequestException:
            print(f"Weather attempt {attempt + 1} failed, trying again...")
            time.sleep(1)
        else:
            return f"{city}: {reply.text}"
    return f"Could not get the weather for {city}. The weather service is not available."

def get_today():
    return str(date.today())

while True:
    question=input("You:")
    if question=="quit":
        break

    messages=[{"role":"user","content":question}]

    try:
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
    except openai.APIError as e:
        print("AI: Sorry, the AI service is not working right now. Please try again later.")
        print("Error type:",type(e).__name__)
    else:
        print("AI:",final.output_text)
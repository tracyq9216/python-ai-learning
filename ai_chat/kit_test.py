import json
from dotenv import load_dotenv
from openai import OpenAI
from kit_rules import rules

load_dotenv(override=True)
client=OpenAI()

expected={"2-3":4,"4-5":6,"6-7":8,"8-10":10}
topics=["animals","fruit"]

passed=0
failed=0

for topic in topics:
    for age in expected:
        response=client.responses.create(
            model="gpt-6-luna",
            instructions=rules,
            input=f"Topic:{topic}\nAge:{age}",
        )
        cards=json.loads(response.output_text)["cards"]
        count=len(cards)
        if count==expected[age]:
            print(f"PASS  {topic} {age}: {count} cards")
            passed+=1
        else:
            print(f"FAIL {topic} {age}: {count} cards, expected {expected[age]}")
            failed+=1

print(f"Done: {passed} passed, {failed} failed")
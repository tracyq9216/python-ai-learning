import json
from dotenv import load_dotenv
from openai import OpenAI
from kit_rules import rules
from kit_judge import find_hard_words
import time

load_dotenv(override=True)
client=OpenAI()

expected={"2-3":4,"4-5":6,"6-7":8,"8-10":10}
topics=["animals","fruit"]
MODEL="gpt-6-luna"

start=time.time()
passed=0
failed=0

for topic in topics:
    for age in expected:
        response=client.responses.create(
            model=MODEL,
            instructions=rules,
            input=f"Topic:{topic}\nAge:{age}",
        )
        data = json.loads(response.output_text)
        cards = data["cards"]
        count=len(cards)
        starts = []
        for card in cards:
            first_two = card["sentence_en"].lower().split()[:2]
            starts.append(" ".join(first_two))
        most = 0
        for s in starts:
            if starts.count(s) > most:
                most = starts.count(s)
        words = []
        for card in cards:
            words.append(card["english"])
        upper=0
        for w in words:
            if w != w.lower():
                upper+=1
        hard = find_hard_words(words, age)
        if count == expected[age] and (age == "2-3" or most <= 2) and hard == [] and upper==0:
            print(f"PASS  {topic} {age}: {count} cards")
            passed+=1
        else:
            print(f"FAIL {topic} {age}: {count} cards, expected {expected[age]}, same start {most}, too hard{hard}, upper{upper}")
            failed+=1
        
        print(f"  group: {data['group']} | words: {', '.join(words)}")

print(f"{MODEL}:{passed} passed, {failed} failed, {time.time()-start:.0f} seconds")
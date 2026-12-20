import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)
client = OpenAI()

judge_rules = """You are an early-childhood teacher checking a word list for children.
The children are from Chinese-English bilingual families.
A word is fine if the children know the thing in daily life either language, even if the English word is new to them: learning that word is a goal.
Only list words for things most of these children have never seen or heard of.
Examples of fine words: lychee, dragon fruit, papaya, guava, passion fruit, guinea pig, canary.
Examples of too-hard words: citron, bergamot, calamondin.
The user gives the child's age and a list of English words.
List the words that most children of that age would NOT know or would not meet in daily life.
Reply with JSON only: {"too_hard": ["...", "..."]}
If all words are fine, reply {"too_hard": []}"""

def find_hard_words(words, age):
    response = client.responses.create(
        model="gpt-6-luna",
        instructions=judge_rules,
        input=f"Age: {age}\nWords: {', '.join(words)}",
    )
    return json.loads(response.output_text)["too_hard"]
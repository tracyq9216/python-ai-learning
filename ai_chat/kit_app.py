import json
import streamlit as st
from openai import OpenAI

client=OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

def get_text(stream):
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta

st.title("Bilingual Kit for Little Learners")

rules = """You make bilingual word cards (English and Chinese) for young children.
The user gives a topic and the child's age. Match the age:
- 2-3: 4 very simple words, sentence of 2-4 words.
- 4-5: 6 words, short sentence of 4-6 words.
- 6-7: 8 words, one full sentence.
- 8-10: 10 words, a richer sentence.
Use simple, positive, everyday words. Chinese in simplified characters.
Reply with JSON only, in this shape:
{"cards": [{"english": "...", "chinese": "...", "pinyin": "...", "sentence_en": "...", "sentence_zh": "..."}]}"""

story_rules = """You write short bilingual (English and Chinese) materials for young children.
The user gives a topic, the child's age, and the kind: Song or Story.
Song: a short rhyming song with a simple repeating line, easy to sing.
Story: a short, warm story with a happy ending.
Match the age:
- 2-3: 4 short lines.
- 4-5: 6-8 lines.
- 6-7: 10-12 lines.
- 8-10: up to 16 lines.
Start with a short title in both languages.
Write each line in English, then a Chinese (simplified) line right below it.
For songs, the English lines rhyme, and the Chinese lines rhyme too on their own: keep the meaning close, not word-for-word.
Leave a blank line between every line.
Use simple, positive, everyday words. Nothing scary or sad."""

topic=st.text_input("Topic (English or Chinese)")
age=st.selectbox("Child's age",["2-3","4-5","6-7","8-10"])
kind=st.radio("What to make",["Word cards","Song","Story"],horizontal=True)

if "result" not in st.session_state:
    st.session_state["result"]=""

if st.button("Make it"):
    if topic=="":
        st.warning("Please type a topic.")
    else:
        if kind == "Word cards":
            with st.spinner("Making cards..."):
                response=client.responses.create(
                    model="gpt-6-luna",
                    instructions=rules,
                    input=f"Topic:{topic}\nAge:{age}",
                )
            try:
                data=json.loads(response.output_text)
            except json.JSONDecodeError:
                st.error("The AI reply was not valid JSON. Please try again.")
            else:
                lines=[]
                for card in data["cards"]:
                    with st.container(border=True):
                        st.subheader(f"{card['english']} {card['chinese']}")
                        st.caption(card["pinyin"])
                        st.write(card["sentence_en"])
                        st.write(card["sentence_zh"])
                    lines.append(f"{card['english']} {card['chinese']} {card['pinyin']}")
                    lines.append(card["sentence_en"])
                    lines.append(card["sentence_zh"])
                    lines.append("")
                st.session_state["result"]="\n".join(lines)

        else:
            stream = client.responses.create(
                model="gpt-6-luna",
                instructions=story_rules,
                input=f"Topic: {topic}\nAge: {age}\nKind: {kind}",
                stream=True,
            )
            answer=st.write_stream(get_text(stream))
            st.session_state["result"]=answer

if st.session_state["result"]!="":
    st.download_button(
        "Download(.txt)",
        st.session_state["result"],
        file_name="kit.txt",
        on_click="ignore",
    )
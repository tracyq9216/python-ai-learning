import json
import streamlit as st
from openai import OpenAI
import streamlit.components.v1 as components

client=OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

def get_text(stream):
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta

def cards_to_html(cards,topic):
    style="""<style>
body {font-family:sans-serif; background:white; color:black; padding:16px;}
.grid {display:grid; grid-template-columns: 1fr 1fr; gap: 15px;}
.card {border: 3px solid #333; border-radius: 16px;
padding: 24px; text-align: center; break-inside: avoid;}
.word { font-size: 40px; font-weight: bold; }
.pinyin {font-size:22px;color:#666;}
.sentence {font-size:20px;margin-top:12px;}
</style>"""
    parts=[]
    for card in cards:
        parts.append(f"""<div class="card">
<div class="word">{card['english']}<br>{card['chinese']}
</div>
<div class="pinyin">{card['pinyin']}</div>
<div class="sentence">{card['sentence_en']}<br>
{card['sentence_zh']}</div>
</div>""")
    head="<html><head><meta charset='utf-8'>"+style+"</head><body>"
    return head + "<h1>" + topic +"</h1><div class='grid'>"+"".join(parts)+"</div></body></html>"

def story_to_html(text, topic, kind):
    style="""<style>
body{font-family:sans-serif; background:white; color:black; padding:24px;}
h1{font-size:32px;}
p{font-size:22px; line-height:1.5; margin:4px 0;}
</style>"""
    parts=[]
    for line in text.split("\n"):
        if line.strip() != "":
            parts.append(f"<p>{line}</p>")
    head = "<html><head><meta charset='utf-8'>" + style + "</head><body>"
    return head + "<h1>" + topic + " - " + kind + "</h1>" + "".join(parts) + "</body></html>"

st.title("Bilingual Kit for Little Learners")

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
password = st.text_input("Enter password", type="password")
if password != st.secrets["APP_PASSWORD"]:
    st.info("Enter the correct password to use this app")
    st.stop()

st.caption("Made by AI. Please check the content before using it with children.")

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
Use simple, positive, everyday words. Nothing scary or sad.
Plain text only: no Markdown symbols like ** or #."""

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
                st.session_state["html"]=cards_to_html(data["cards"],topic)

        else:
            stream = client.responses.create(
                model="gpt-6-luna",
                instructions=story_rules,
                input=f"Topic: {topic}\nAge: {age}\nKind: {kind}",
                stream=True,
            )
            answer=st.write_stream(get_text(stream))
            st.session_state["result"]=answer
            st.session_state["html"] = story_to_html(answer, topic, kind) 
if "html" not in st.session_state:
    st.session_state["html"]=""

if st.session_state["result"]!="":
    st.download_button(
        "Download(.txt)",
        st.session_state["result"],
        file_name=f"{topic}_{kind}.txt",
        on_click="ignore",
    )

if st.session_state["html"]!="":
    with st.expander("Print preview"):
        components.html(st.session_state["html"],height=800,scrolling=True)
    st.download_button(
        "Download printable (.html)",
        st.session_state["html"],
        file_name=f"{topic}_{kind}.html",
        mime="text/html",
        on_click="ignore",
    )
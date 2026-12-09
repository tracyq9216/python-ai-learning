import json
import streamlit as st
from openai import OpenAI

client=OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

st.title("Bilingual Kit for Little Learners")

rules="""You make bilingual word cards (English and Chinese) for young childen.
The user gives a topic and the child's age. Match the age:
- 2-3: 4 very simple words, sentence of 2-4 words.
- 4-5: 6 words, short sentence of 4-6 words.
- 6-7: 8 words, one full sentence.
- 8-10: 10 words, a richer sentence.
Use simple, positive, everyday words. Chinses in simplified characters.
Reply with JSON only, in this shape:
{"cards":[{"english}:"...","chinese":"...","pinyin":"...","sentence_en":"...","sentence_zh":"..."}]}"""

topic=st.text_input("Topic (English or Chinese)")
age=st.selectbox("Child's age",["2-3","4-5","6-7","8-10"])

if st.button("Make word cards"):
    if topic=="":
        st.warning("Please type a topic.")
    else:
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
            for card in data["cards"]:
                with st.container(border=True):
                    st.subheader(f"{card['english']} {card['chinese']}")
                    st.caption(card["pinyin"])
                    st.write(card["sentence_en"])
                    st.write(card["sentence_zh"])
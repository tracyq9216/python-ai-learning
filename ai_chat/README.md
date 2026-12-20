# Bilingual Kit

Make Chinese-English learning materials for young children in seconds.
Pick a topic and an age, get word cards, a song, or a short story.

## Live app

https://bilingual-kit.streamlit.app (Password needed, ask the author.)

## Who it is for

Teachers and parents of Chinese-English bilingual families.

## Features

- Word cards: english, chinese, pinyin, and an example sentence
- Song and a short story
- Print preview and download (.txt and printable .html)
- Remembers learned words, so new cards use new words

## How it works

- `kit_app.py`: the Streamlit app
- `kit_rules.py`: the rules (prompts) sent to the AI
- `kit_test.py`: automatic test, 2 topics x 4 ages
- `kit_judge.py`: a second AI checks if words are too hard

## Built with

Python, Streamlit, OpenAI API (model gpt-6-luna)

## Limits

- Made by AI. Please check before use.
- Learned words reset when the app restarts.
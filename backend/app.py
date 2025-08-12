import re
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv
import os

# =========================
# Setup
# =========================

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY", "pollinations")
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://text.pollinations.ai/openai")
MODEL = "openai"
client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or restrict to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],  # allow POST, GET, OPTIONS, etc.
    allow_headers=["*"],  # allow all headers
)

# Database initialization
DB_FILE = "cache.db"


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS word_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_word TEXT,
            second_word TEXT,
            result TEXT,
            emoji TEXT
        )
    """
    )
    conn.commit()
    conn.close()


init_db()

# =========================
# DB Helpers
# =========================


def fetch_from_cache(first_word: str, second_word: str) -> Optional[dict]:
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT result, emoji FROM word_cache
        WHERE (first_word = ? AND second_word = ?)
           OR (first_word = ? AND second_word = ?)
    """,
        (first_word, second_word, second_word, first_word),
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"result": row[0], "emoji": row[1]}
    return None


def insert_into_cache(first_word: str, second_word: str, result: str, emoji: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO word_cache (first_word, second_word, result, emoji)
        VALUES (?, ?, ?, ?)
    """,
        (first_word, second_word, result, emoji),
    )
    conn.commit()
    conn.close()


# =========================
# LLM Word Crafting
# =========================


def capitalize_first_letter(s: str) -> str:
    return s[0].upper() + s[1:] if s else s


def generate_word(first_word: str, second_word: str) -> dict:
    system_prompt = (
        "You are a helpful assistant that helps people to craft new things by combining two words into a new word. "
        + f"The most important rules that you have to follow with every single answer that you are not allowed to use the words "
        + first_word
        + " and "
        + second_word
        + " as part of your answer and that you are only allowed to answer with one thing. "
        + "DO NOT INCLUDE THE WORDS "
        + first_word
        + " and "
        + second_word
        + " as part of the answer!!!!! The words "
        + first_word
        + " and "
        + second_word
        + " may NOT be part of the answer. "
        + "No sentences, no phrases, no multiple words, no punctuation, no special characters, no numbers, no emojis, no URLs, no code, no commands, no programming"
        + "The answer has to be a noun. "
        + "The order of the both words does not matter, both are equally important. "
        + "The answer has to be related to both words and the context of the words. "
        + "The answer can either be a combination of the words or the role of one word in relation to the other. "
        + "Answers can be things, materials, people, companies, animals, occupations, food, places, objects, emotions, events, concepts, natural phenomena, body parts, vehicles, sports, clothing, furniture, technology, buildings, technology, instruments, beverages, plants, academic subjects and everything else you can think of that is a noun."
        + f"Use the following format for the output: <result>new_word</result>"
    )

    # 1️⃣ Generate the main word
    completion = (
        client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"Reply with the result of what would happen if you combine {first_word} and {second_word}. The answer has to be related to both words and the context of the words and may not contain the words themselves.",
                },
            ],
            temperature=0.7,
        )
        .choices[0]
        .message.content
    )
    answer = completion.strip()
    answer = re.sub(r"<result>(.*?)</result>", r"\1", answer)
    print(answer)

    # 2️⃣ Generate an emoji for the word
    emoji_completion = (
        client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": f"Reply with one emoji for the word. Use the UTF-8 encoding. Use the following format for the output: <emoji>emoji</emoji>",
                },
                {"role": "user", "content": answer},
            ],
            temperature=0.7,
        )
        .choices[0]
        .message.content
    )
    emoji = emoji_completion.strip()
    emoji = re.sub(r"<emoji>(.*?)</emoji>", r"\1", emoji)
    print(emoji)

    return {"result": capitalize_first_letter(answer), "emoji": emoji}


def craft_new_word(first_word: str, second_word: str) -> dict:
    cached = fetch_from_cache(first_word, second_word)
    if cached:
        return cached

    result = generate_word(first_word, second_word)
    insert_into_cache(first_word, second_word, result["result"], result["emoji"])
    return result


# =========================
# API Models
# =========================


class WordPair(BaseModel):
    first: str
    second: str


# =========================
# Routes
# =========================


@app.get("/")
def get_default_pairs():
    pairs = [
        ("Water", "Fire"),
        ("Water", "Earth"),
        ("Fire", "Earth"),
        ("Water", "Air"),
        ("Earth", "Air"),
        ("Fire", "Air"),
    ]
    response = {}
    for f, s in pairs:
        response[f"{f} + {s}"] = craft_new_word(f, s)
    return response


@app.post("/")
def create_word(pair: WordPair):
    if not pair.first or not pair.second:
        raise HTTPException(status_code=400, detail="Both words are required.")
    first = capitalize_first_letter(pair.first.strip().lower())
    second = capitalize_first_letter(pair.second.strip().lower())
    return craft_new_word(first, second)


# =========================
# Run Server
# =========================
if __name__ == "__main__":
    os.system("uvicorn app:app --host 0.0.0.0 --port 3000 --reload")

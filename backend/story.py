from groq import Groq
import json
import os

GROQ_API_KEY = "YOUR_GROQ_API_KEY"
client = Groq(api_key=GROQ_API_KEY)

def get_story(user_query):
    system_instruction = """
    You output ONLY JSON.

    Create 6-panel JSON:
    {
        "Panel1": {"Learner": "...", "Teacher": "..."},
        "Panel2": {...},
        "Panel3": {...},
        "Panel4": {...},
        "Panel5": {...},
        "Panel6": {"Learner": "...", "Teacher": "..."}
    }
    """

    stream = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_query}
        ],
        stream=True
    )

    raw = ""
    for chunk in stream:
        raw += chunk.choices[0].delta.content or ""

    raw = raw.strip()

    # JSON cleanup
    if raw.startswith("```"):
        raw = raw.strip("`")
        raw = raw.replace("json", "").strip()

    raw = raw[raw.find("{"): raw.rfind("}")+1]
    print(raw)
    return json.loads(raw)

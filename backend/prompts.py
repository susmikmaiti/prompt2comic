from groq import Groq
import json
import os
import re
import time

GROQ_API_KEY = "YOUR_GROQ_API_KEY"
client = Groq(api_key=GROQ_API_KEY)

MAX_RETRIES = 3  # If Groq returns broken JSON, retry automatically.


def clean_and_extract_json(raw: str) -> str:
    """
    Cleans streamed LLM output and extracts top-level JSON reliably.
    """

    raw = raw.strip()

    # Remove ```json fences
    if raw.startswith("```"):
        raw = raw.replace("```json", "").replace("```", "").strip()

    # Extract first {...} block
    if "{" in raw and "}" in raw:
        raw = raw[raw.index("{") : raw.rfind("}") + 1]

    # FIX common truncation errors:
    # - missing closing quotes
    # - dangling commas
    raw = re.sub(r',\s*}', '}', raw)                   # remove trailing comma before }
    raw = re.sub(r'"\s*[,}]', lambda m: '"' + m.group(0)[1:], raw)

    # Fix missing closing quotes: find unmatched quote counts
    for i in range(1, 7):
        key = f'"Prompt{i}"'
        if key in raw:
            # If the prompt string is not properly closed, close it
            pattern = rf'"Prompt{i}"\s*:\s*"([^"]*)$'
            if re.search(pattern, raw):
                raw = re.sub(pattern, rf'"Prompt{i}": "\1"' , raw)

    return raw


def is_valid_prompt_json(data: dict) -> bool:
    """Check for exactly 6 non-empty prompts."""
    if not isinstance(data, dict):
        return False
    for i in range(1, 7):
        key = f"Prompt{i}"
        if key not in data:
            return False
        if not isinstance(data[key], str):
            return False
        if len(data[key].strip()) < 5:
            return False
    return True


def request_prompts_from_groq(story_json: dict) -> str:
    """Send prompt request to Groq and retrieve raw streamed output."""
    system_instruction = """
    You output ONLY valid JSON.

    Convert each of the 6 story panels into a Stable Diffusion prompt.

    FORMAT REQUIRED:
    {
      "Prompt1": "...",
      "Prompt2": "...",
      "Prompt3": "...",
      "Prompt4": "...",
      "Prompt5": "...",
      "Prompt6": "..."
    }

    RULES:
    - EXACTLY 6 prompts.
    - <= 70 tokens each.
    - NO dialogue; ONLY visual description.
    - Vivid comic-book style.
    - Use template:
      <subject>, <scene>, <comic style>, <details>, <camera angle>,
      <lighting>, highly detailed, sharp focus, masterpiece, 8k
    - ABSOLUTELY NO TEXT outside the JSON braces.
    """

    user_content = f"Convert this story into 6 image prompts:\n\n{json.dumps(story_json, indent=2)}"

    stream = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_content},
        ],
        temperature=0.4,
        top_p=1,
        stream=True,
        max_completion_tokens=2048
    )

    raw = ""
    print("📥 Receiving streamed JSON from Groq...")
    for chunk in stream:
        piece = chunk.choices[0].delta.content or ""
        print(piece, end="")
        raw += piece

    print("\n")
    return raw


def get_prompts(story_json: dict):
    """
    Complete, safe, robust version.
    Retries up to 3 times until valid JSON is obtained.
    """

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"\n🔄 Attempt {attempt}/{MAX_RETRIES}...\n")

            raw = request_prompts_from_groq(story_json)
            cleaned = clean_and_extract_json(raw)

            print("🧩 Cleaned JSON:")
            print(cleaned)
            print("-" * 60)

            parsed = json.loads(cleaned)

            if is_valid_prompt_json(parsed):
                print("✅ Valid prompt JSON received.")
                return parsed

            print("⚠ JSON parsed but structure incomplete. Retrying...\n")

        except Exception as e:
            print(f"❌ Error parsing JSON: {e}")
            print("Retrying...\n")

        time.sleep(1)

    raise ValueError("❌ Failed to generate valid prompt JSON after 3 retries.")

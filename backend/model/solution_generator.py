import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


BACKEND_FOLDER = Path(__file__).resolve().parents[1]
ENV_FILE = BACKEND_FOLDER / ".env"

load_dotenv(dotenv_path=ENV_FILE)

API_KEY = os.getenv("GEMINI_API_KEY")

client = None

if API_KEY:
    client = genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(
            timeout=30000,
            retry_options=types.HttpRetryOptions(
                attempts=1
            )
        )
    )


def fallback_solution(title, description):

    problem_text = f"{title} {description}".lower()

    if any(word in problem_text for word in [
        "water", "leak", "pipe", "drinking", "flood"
    ]):
        return [
            "Inspect the damaged pipeline and identify the exact leakage location.",
            "Repair or replace the damaged water supply pipes immediately.",
            "Stop unnecessary water flow until the leakage is repaired.",
            "Arrange temporary drinking water facilities for affected residents.",
            "Conduct regular pipeline inspections to prevent future leakage."
        ]

    elif any(word in problem_text for word in [
        "waste", "garbage", "rubbish", "dustbin"
    ]):
        return [
            "Arrange regular door-to-door garbage collection.",
            "Install separate dustbins for wet and dry waste.",
            "Clean the affected streets and public areas regularly.",
            "Ensure safe disposal of collected garbage.",
            "Conduct community awareness programmes about waste management."
        ]

    elif any(word in problem_text for word in [
        "road", "pothole", "street"
    ]):
        return [
            "Inspect the damaged road and identify dangerous sections.",
            "Repair potholes using suitable road construction materials.",
            "Install warning signs near damaged road sections.",
            "Improve road drainage to prevent water damage.",
            "Schedule regular road maintenance and safety inspections."
        ]

    elif any(word in problem_text for word in [
        "electricity", "power", "current", "street light"
    ]):
        return [
            "Inspect the electrical connections to identify the fault.",
            "Repair damaged wires and faulty electrical equipment.",
            "Restore power supply to affected households.",
            "Install or repair streetlights in dark public areas.",
            "Conduct regular electrical safety inspections."
        ]

    return [
        "Inspect the affected area and identify the main cause.",
        "Collect feedback from residents about the problem.",
        "Inform the responsible local government department.",
        "Prepare a practical action plan to resolve the issue.",
        "Monitor the improvement and collect community feedback."
    ]


def parse_solutions(answer):

    solutions = []

    for line in answer.splitlines():

        cleaned = line.strip()

        cleaned = re.sub(
            r"^(?:solution\s*)?\d+\s*[\.\):\-]\s*",
            "",
            cleaned,
            flags=re.IGNORECASE
        )

        cleaned = cleaned.strip("*-• \t")

        if cleaned and len(cleaned) > 10:
            solutions.append(cleaned)

    return solutions


def generate_solution(title, description):

    title = str(title or "").strip()
    description = str(description or "").strip()

    fallback = fallback_solution(title, description)

    if not client:
        print("Gemini API key not found. Using 5 fallback solutions.")
        return fallback

    prompt = f"""
You are CivicSolve AI, a community problem-solving assistant in India.

Problem Title: {title}

Problem Description: {description}

Your task:
Generate EXACTLY FIVE different and practical solutions
for this specific community problem.

Strict instructions:
1. Return exactly 5 solutions.
2. Number them from 1 to 5.
3. Each solution must be a complete sentence.
4. Use simple English.
5. Maximum 20 words per solution.
6. Every solution must be different.
7. Give realistic actions that local authorities or residents can take.
8. Do not write headings, introductions or conclusions.
9. Never return only one solution.
10. Do not use the word Draft.

Required format:

1. First solution.
2. Second solution.
3. Third solution.
4. Fourth solution.
5. Fifth solution.
"""

    try:

        print("Generating 5 AI solutions...")

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=400
            )
        )

        answer = response.text or ""

        solutions = parse_solutions(answer)

        if len(solutions) != 5:
            print(
                "Gemini returned",
                len(solutions),
                "solutions instead of 5."
            )
            print("Using 5 fallback solutions.")
            return fallback

        print("Exactly 5 AI solutions generated successfully!")

        return solutions

    except Exception as error:

        print("Gemini error:", str(error))
        print("Using 5 fallback solutions.")

        return fallback
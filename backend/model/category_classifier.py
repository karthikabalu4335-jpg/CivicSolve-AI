import os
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
            timeout=5000,
            retry_options=types.HttpRetryOptions(
                attempts=1
            )
        )
    )


def fallback_category(title, description):

    text = (title + " " + description).lower()

    if any(word in text for word in [
        "water", "drinking", "shortage", "pipeline",
        "flood", "tap", "borewell", "drainage"
    ]):
        return "Water"

    elif any(word in text for word in [
        "road", "pothole", "traffic", "street damage",
        "bridge", "footpath"
    ]):
        return "Road"

    elif any(word in text for word in [
        "waste", "garbage", "dustbin", "cleanliness",
        "rubbish", "trash", "dump"
    ]):
        return "Waste"

    elif any(word in text for word in [
        "electricity", "power cut", "current",
        "street light", "electric", "transformer"
    ]):
        return "Electricity"

    elif any(word in text for word in [
        "hospital", "health", "medical", "doctor",
        "clinic", "medicine"
    ]):
        return "Healthcare"

    return "Other"


def classify_problem(title, description):

    # Fast local classification first
    category = fallback_category(title, description)

    if category != "Other":
        print("Local category:", category)
        return category

    # Use Gemini only when local classification is uncertain
    if not client:
        return "Other"

    prompt = f"""
Classify this community problem into exactly one category.

Allowed categories:
Water, Road, Waste, Electricity, Healthcare, Other.

Problem title: {title}
Problem description: {description}

Return only the category name.
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=10
            )
        )

        category = (response.text or "").strip()

        allowed_categories = [
            "Water",
            "Road",
            "Waste",
            "Electricity",
            "Healthcare",
            "Other"
        ]

        for item in allowed_categories:
            if category.lower() == item.lower():
                print("Gemini AI category:", item)
                return item

        return "Other"

    except Exception as error:
        print("AI category error:", error)
        return "Other"
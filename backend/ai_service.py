import os
from openai import OpenAI
from dotenv import load_dotenv
import json

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def analyze_ticket(description: str):
    prompt = f"""
You are an AI ticket analyzer.

Return ONLY JSON:

{{
  "category": "",
  "summary": "",
  "severity": "",
  "resolution_path": "",
  "sentiment": "",
  "department": "",
  "confidence_score": 0,
  "estimated_time": ""
}}

Ticket:
{description}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    content = response.choices[0].message.content

    try:
        return json.loads(content)
    except:
        return {
            "category": "Other",
            "summary": "Could not parse",
            "severity": "Low",
            "resolution_path": "Assign",
            "sentiment": "Neutral",
            "department": "Support",
            "confidence_score": 50,
            "estimated_time": "1 day"
        }

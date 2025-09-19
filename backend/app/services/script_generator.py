import os
import requests
import logging

from app.config import settings

logger = logging.getLogger(__name__)
logger.propagate = True


def generate_script_with_perplexity(system_prompt: str, prompt: str, model: str) -> str:
    api_key = settings.get_perplexity_key()
    if not api_key:
        raise RuntimeError("PERPLEXITY_API_KEY environment variable not set")
    url = "https://api.perplexity.ai/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    }
    response = requests.post(url, headers=headers, json=data)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def generate_script_with_openai(system_prompt: str, prompt: str, model: str) -> str:
    client = settings.get_openai_client()
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ]
    res = client.chat.completions.create(model=model, messages=messages)
    return res.choices[0].message.content
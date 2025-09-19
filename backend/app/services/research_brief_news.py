import requests
import logging
import os

logger = logging.getLogger(__name__)
logger.propagate = True

class ResearchToolNews:
    name = "research_brief_news"
    description = "Generates a research brief for news podcasts using Perplexity API."

    def __init__(self, api_key=None):
        if api_key is None:
            api_key = os.environ.get("PERPLEXITY_API_KEY")
        self.api_key = api_key

    def run(self, prompt, speakers=2, style=None, personalities=None):
        if not self.api_key:
            raise RuntimeError("PERPLEXITY_API_KEY environment variable not set")
        url = "https://api.perplexity.ai/chat/completions"  # Updated endpoint
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        system_prompt = (
            f"You are a user prompt enricher who understands and enriches the user request to create a brief for the researcher to follow in the next step. Stay focused on the user's intent. "
            f"The user wants a podcast about: '{prompt}'"
        )
        data = {
            "model": "sonar-pro",
            "messages": [{"role": "user", "content": system_prompt}],
            "temperature": 0.7,
            "max_tokens": 600
        }
        try:
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            brief = result["choices"][0]["message"]["content"].strip()
            logger.info(f"[RESEARCH_BRIEF_NEWS] Research brief generated: {brief}")
        except Exception as e:
            logger.error(f"[RESEARCH_BRIEF_NEWS] Perplexity API error: {str(e)}")
            brief = None
        return brief

from langchain.tools.base import BaseTool
import json
import os
import logging
import openai

logger = logging.getLogger(__name__)
logger.propagate = True

class ResearchBriefTool(BaseTool):
    name: str = "research_brief"
    description: str = "Generates a clear and concise research brief for the podcast resercher to follow."

    def _run(self, *args, run_manager=None, **kwargs):
        logger = logging.getLogger(__name__)
        if args and isinstance(args[0], dict):
            tool_input = args[0]
        else:
            tool_input = kwargs
        prompt = tool_input.get("prompt")
        speakers = tool_input.get("speakers", 2)
        style = tool_input.get("style")
        personalities = tool_input.get("personalities")
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY environment variable not set")
        client = openai.OpenAI(api_key=api_key)
        system_prompt = (
            f"You are a user prompt enricher who understands and enriches the user request to create a brief for the researcher to follow in the next step. Stay focused on the user's intent. " 
            f"The user wants a podcast about: '{prompt}'"
        )
        try:
            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{"role": "user", "content": system_prompt}],
                temperature=0.7,
                max_tokens=600
            )
            llm_response = response.choices[0].message.content
            brief = llm_response.strip()
            logger.info(f"[RESEARCH_BRIEF] Research brief generated: {brief}")
        except Exception as e:
            logger.error(f"[RESEARCH_BRIEF] OpenAI API error: {str(e)}")
            brief = None
        return brief

from langchain.tools.base import BaseTool
import requests
import logging

logger = logging.getLogger(__name__)
logger.propagate = True

class ResearcherTool(BaseTool):
    name: str = "researcher"
    description: str = "Performs research for a podcast topic using Perplexity sonar-pro."

    def _run(self, *args, run_manager=None, **kwargs):
        logger = logging.getLogger(__name__)
        if args and isinstance(args[0], dict):
            tool_input = args[0]
        else:
            tool_input = kwargs
        logger.info(f"[RESEARCHER] ResearcherTool started with workflow={tool_input.get('workflow')}, system_prompt={'yes' if tool_input.get('system_prompt') else 'no'}")
        system_prompt = tool_input.get("system_prompt")
        prompt = tool_input.get("prompt")
        style = tool_input.get("style")
        api_url = "https://api.perplexity.ai/v1/chat/completions"
        api_key = "YOUR_PERPLEXITY_API_KEY"  # Replace with your actual key or load from env
        # Prefer research brief (system_prompt); fallback to prompt if not provided
        if system_prompt:
            main_prompt = system_prompt
        elif prompt:
            if style:
                main_prompt = f"Create a detailed outline of the key topics and subtopics that should be covered in a podcast about: {prompt}. Style: {style}. The outline should be concise, informative and actionable."
            else:
                main_prompt = f"Create a detailed outline of the key topics and subtopics that should be covered in a podcast script on: {prompt}. The outline should be concise, informative and actionable."
        else:
            main_prompt = "Create a detailed outline for a podcast script. The outline should be concise, informative and actionable."
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        data = {"model": "sonar-pro", "messages": [{"role": "system", "content": main_prompt}]}
        try:
            response = requests.post(api_url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            research = response.json()["choices"][0]["message"]["content"]
        except Exception:
            research = f"General research outline for: {main_prompt[:60]}..."
        logger.info(f"[RESEARCHER] Research complete. Result length={len(research) if research else 0}.")
        logger.info(f"[RESEARCHER] Research result: {research}")
        return research

    async def _arun(self, *args, **kwargs):
        raise NotImplementedError("Async not implemented for ResearcherTool.")

# Usage example (in LangChain agent):
# researcher_tool = ResearcherTool()
# result = researcher_tool.run(prompt="AI in news", workflow="news")
# print(result)

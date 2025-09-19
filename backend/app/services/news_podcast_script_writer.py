from langchain.tools.base import BaseTool
import requests
import json
import random
import os
import logging

logger = logging.getLogger(__name__)
logger.propagate = True

class NewsPodcastScriptWriterTool(BaseTool):
    name: str = "news_podcast_script_writer"
    description: str = "Generates a news-style podcast script using research, personalities, and target length via Perplexity sonar-pro."

    def _run(self, *args, run_manager=None, **kwargs):
        logger = logging.getLogger(__name__)
        if args and isinstance(args[0], dict):
            tool_input = args[0]
        else:
            tool_input = kwargs
        research = tool_input.get("research")
        personalities = tool_input.get("personalities")
        target_length = tool_input.get("target_length")
        style = tool_input.get("style")
        if not style:
            logger.warning("[NEWS_SCRIPT] No style provided, defaulting to 'news'.")
            style = "news"
        logger.info(f"[NEWS_SCRIPT] Generating news podcast script: research_len={len(research) if research else 0}, personalities={len(personalities) if personalities else 0}, target_length={target_length}, style={style}")
        api_url = "https://api.perplexity.ai/chat/completions"
        api_key = os.environ.get("PERPLEXITY_API_KEY")
        if not api_key:
            logger.error("PERPLEXITY_API_KEY environment variable not set")
            raise RuntimeError("PERPLEXITY_API_KEY environment variable not set")
        personalities_str = json.dumps(personalities)
        speaker_names = ', '.join([p['name'] for p in personalities]) if personalities else ''
        prompt = (
            f"You are a news podcast script writer. Using the following research brief: {research}, "
            f"and these speaker personalities: {personalities_str}, write a news podcast script in the style: {style}. "
            f"The script should be approximately {target_length} words. "
            f"Each line must start with one of these speaker names: [{speaker_names}]. Do not use any other names."
            f"Do not use any Markdown formatting, asterisks, or extra symbols. Each speaker line must start with the exact speaker name, followed by a colon and a space, e.g., 'Maya: Hello'. Do not use '**Maya**:' or '*Maya*:'."
        )
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        data = {"model": "sonar-pro", "messages": [{"role": "user", "content": prompt}]}
        try:
            response = requests.post(api_url, headers=headers, json=data, timeout=120)
            response.raise_for_status()
            script = response.json()["choices"][0]["message"]["content"]
            logger.info(f"[NEWS_SCRIPT] Script generated successfully. Length={len(script) if script else 0}")
            # Store script in static/scripts as a text file using podcast processor's naming format
            scripts_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'static', 'scripts')
            os.makedirs(scripts_dir, exist_ok=True)
            import datetime
            import re
            # Use the same file naming as podcast processor: sanitized_prompt_YYYYMMDDTHHMMSSZ.txt
            prompt_text = tool_input.get("prompt") or research or "news"
            sanitized_prompt = re.sub(r'[^a-zA-Z0-9_\- ]', '', str(prompt_text))[:40].replace(' ', '_')
            timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
            filename = f"{sanitized_prompt}_{timestamp}.txt"
            file_path = os.path.join(scripts_dir, filename)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(script)
            logger.info(f"[NEWS_SCRIPT] Script saved to {file_path}")
        except Exception as e:
            logger.error(f"[NEWS_SCRIPT] Error generating script: {str(e)}")
            script = ""
        return script

    async def _arun(self, *args, **kwargs):
        raise NotImplementedError("Async not implemented for NewsPodcastScriptWriterTool.")

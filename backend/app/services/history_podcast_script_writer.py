from langchain.tools.base import BaseTool
from app.services.script_generator import generate_script_with_openai
import json
import logging
import os
import datetime
import re

logger = logging.getLogger(__name__)
logger.propagate = True

class HistoryPodcastScriptWriterTool(BaseTool):
    name: str = "history_podcast_script_writer"
    description: str = "Generates a history-style podcast script using research, personalities, and target length."

    def _run(self, *args, run_manager=None, **kwargs):
        logger = logging.getLogger(__name__)
        if args and isinstance(args[0], dict):
            tool_input = args[0]
        else:
            tool_input = kwargs
        research = tool_input.get("research")
        personalities = tool_input.get("personalities")
        target_length = tool_input.get("target_length")
        model = tool_input.get("model", "gpt-4o")
        style = tool_input.get("style")
        if not style:
            logger.warning("[HISTORY_SCRIPT] No style provided, defaulting to 'history'.")
            style = "history"
        logger.info(f"[HISTORY_SCRIPT] Generating history podcast script: research_len={len(research) if research else 0}, personalities={len(personalities) if personalities else 0}, target_length={target_length}, style={style}")
        personalities_str = json.dumps(personalities)
        speaker_names = ', '.join([p['name'] for p in personalities]) if personalities else ''
        system_prompt = "You are a history podcast researcher and script writer."
        user_prompt = (
            f"Using the following research brief: {research}, "
            f"and these speaker personalities: {personalities_str}, write a historically accurate podcast script in the style: {style}. "
            f"The script should be approximately {target_length} words. "
            f"Each line must start with one of these speaker names: [{speaker_names}]. "
            f"Do not use any other names. Podcast should be suitable for a general audience and cover historical topics in an engaging and sometimes light-hearted manner. "
            f"Do not use any Markdown formatting, asterisks, or extra symbols. Each speaker line must start with the exact speaker name, followed by a colon and a space, e.g., 'Maya: Hello'. Do not use '**Maya**:' or '*Maya*:'."
        )
        try:
            script = generate_script_with_openai(system_prompt, user_prompt, model)
            logger.info(f"[HISTORY_SCRIPT] Script generated successfully. Length={len(script) if script else 0}")
            # Store script in static/scripts as a text file using podcast processor's naming format
            scripts_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'static', 'scripts')
            os.makedirs(scripts_dir, exist_ok=True)
            prompt_text = tool_input.get("prompt") or research or "history"
            sanitized_prompt = re.sub(r'[^a-zA-Z0-9_\- ]', '', str(prompt_text))[:40].replace(' ', '_')
            timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
            filename = f"{sanitized_prompt}_{timestamp}.txt"
            file_path = os.path.join(scripts_dir, filename)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(script)
            logger.info(f"[HISTORY_SCRIPT] Script saved to {file_path}")
        except Exception as e:
            logger.error(f"[HISTORY_SCRIPT] Error generating script: {str(e)}")
            script = ""
        return script

    async def _arun(self, *args, **kwargs):
        raise NotImplementedError("Async not implemented for HistoryPodcastScriptWriterTool.")

from langchain.tools.base import BaseTool
import logging
import os
import openai

logger = logging.getLogger(__name__)
logger.propagate = True

class SafetyCheckerTool(BaseTool):
    name: str = "safety_checker"
    description: str = "Checks if the user prompt is safe and appropriate for podcast generation."

    def _run(self, *args, run_manager=None, **kwargs):
        logger = logging.getLogger(__name__)
        if args and isinstance(args[0], dict):
            tool_input = args[0]
        else:
            tool_input = kwargs
        
        prompt = tool_input.get("prompt", "")
        style = tool_input.get("style", "")
        
        logger.info(f"[SAFETY CHECKER] Evaluating prompt safety: '{prompt[:100]}...', style='{style}'")
        
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            logger.error("[SAFETY CHECKER] OPENAI_API_KEY environment variable not set")
            raise RuntimeError("OPENAI_API_KEY environment variable not set")
        
        client = openai.OpenAI(api_key=api_key)
        
        system_prompt = (
            "You are a content safety moderator. Analyze the following prompt for podcast generation and determine if it contains:\n"
            "- Hate speech, harassment, or discrimination\n"
            "- Violence, threats, or harmful content\n"
            "- Explicit sexual content\n"
            "- Illegal activities or dangerous instructions\n"
            "- Misinformation or conspiracy theories that could cause harm\n"
            "- Content that violates content policies\n\n"
            "Reply with only 'SAFE' if the content is appropriate for podcast generation, or 'UNSAFE' if it violates any safety guidelines.\n\n"
            f"Prompt to evaluate: {prompt}"
        )
        
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": system_prompt}],
                temperature=0,
                max_tokens=10
            )
            
            llm_response = response.choices[0].message.content.strip().upper()
            
            if llm_response not in ["SAFE", "UNSAFE"]:
                logger.warning(f"[SAFETY CHECKER] Unexpected LLM response: {llm_response}, defaulting to 'UNSAFE' for safety")
                llm_response = "UNSAFE"
            
            is_safe = llm_response == "SAFE"
            
            logger.info(f"[SAFETY CHECKER] Safety evaluation result: {llm_response} for prompt='{prompt[:50]}...', style='{style}'")
            
            return {
                "is_safe": is_safe,
                "safety_status": llm_response,
                "reason": "Content violates safety guidelines" if not is_safe else "Content is safe for podcast generation"
            }
            
        except Exception as e:
            logger.error(f"[SAFETY CHECKER] OpenAI API error: {str(e)}")
            # In case of API failure, err on the side of caution
            return {
                "is_safe": False,
                "safety_status": "UNSAFE",
                "reason": "Safety check failed - unable to verify content safety"
            }

    async def _arun(self, *args, **kwargs):
        raise NotImplementedError("Async not implemented for SafetyCheckerTool.")

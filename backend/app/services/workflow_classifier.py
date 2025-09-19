from langchain.tools.base import BaseTool
import logging
import os
import openai

logger = logging.getLogger(__name__)
logger.propagate = True

class WorkflowClassifierTool(BaseTool):
    name: str = "workflow_classifier"
    description: str = "Classifies the workflow type (generic, news, or history) based on the prompt and style."

    def _run(self, *args, run_manager=None, **kwargs):
        logger = logging.getLogger(__name__)
        if args and isinstance(args[0], dict):
            tool_input = args[0]
        else:
            tool_input = kwargs
        prompt = tool_input.get("prompt", "")
        style = tool_input.get("style", "")
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY environment variable not set")
        client = openai.OpenAI(api_key=api_key)
        system_prompt = (
            "What describes the following prompt the best? Reply with one word only: news, history, or generic. "
            f"Prompt: {prompt}"
        )
        try:
            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{"role": "user", "content": system_prompt}],
                temperature=0,
                max_tokens=10
            )
            llm_response = response.choices[0].message.content.strip().lower()
            if llm_response not in ["news", "history", "generic"]:
                logger.warning(f"[WORKFLOW CLASSIFIER] Unexpected LLM response: {llm_response}, defaulting to 'generic'")
                llm_response = "generic"
            workflow = llm_response
        except Exception as e:
            logger.error(f"[WORKFLOW CLASSIFIER] OpenAI API error: {str(e)}")
            workflow = "generic"
        logger.info(f"[WORKFLOW CLASSIFIER] Classified workflow as '{workflow}' for prompt='{prompt}', style='{style}'")
        return {"workflow": workflow}

    async def _arun(self, *args, **kwargs):
        raise NotImplementedError("Async not implemented for WorkflowClassifierTool.")

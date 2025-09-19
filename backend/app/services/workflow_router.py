from langchain.tools.base import BaseTool
from app.services.personalities import PersonalitiesTool
from app.services.research_brief import ResearchBriefTool
from app.services.research_brief_news import ResearchToolNews
from app.services.news_podcast_script_writer import NewsPodcastScriptWriterTool
from app.services.history_podcast_script_writer import HistoryPodcastScriptWriterTool
from app.services.generic_podcast_script_writer import GenericPodcastScriptWriterTool
from app.services.workflow_classifier import WorkflowClassifierTool
from app.services.safety_checker import SafetyCheckerTool
from app.utils.error_handler import ErrorHandler
from fastapi import status
from typing import Optional
import logging
import os

logger = logging.getLogger(__name__)
logger.propagate = True

class WorkflowRouterTool(BaseTool):
    name: str = "workflow_router"
    description: str = "Orchestrates enrichment, research, script writing, and returns all podcast context."

    def _run(self, *args, run_manager=None, **kwargs):
        logger.info("[ROUTER] WorkflowRouterTool started.")
        # Accepts both positional and keyword arguments for compatibility with LangChain
        if args and isinstance(args[0], dict):
            tool_input = args[0]
        else:
            tool_input = kwargs
        prompt = tool_input.get("prompt")
        duration = tool_input.get("duration")
        speakers = tool_input.get("speakers", 2)
        style = tool_input.get("style")
        skip_safety_check = tool_input.get("skip_safety_check", False)  # Allow skipping safety check if already done
        logger.info(f"[ROUTER] Inputs: prompt='{prompt}', duration={duration}, speakers={speakers}, style={style}, skip_safety_check={skip_safety_check}")
        
        # --- Safety check (FIRST STEP) - Skip if already done ---
        if not skip_safety_check:
            logger.info("[ROUTER] Running safety check...")
            safety_checker = SafetyCheckerTool()
            safety_result = safety_checker.run({
                "prompt": prompt,
                "style": style
            })
            
            if not safety_result.get("is_safe", False):
                logger.warning(f"[ROUTER] Safety check failed: {safety_result.get('reason', 'Unknown safety violation')}")
                # For background tasks, we should return an error result instead of raising HTTPException
                # The calling code will handle this appropriately
                return {
                    "error": True,
                    "error_type": "safety_violation",
                    "error_message": f"Safety violation: {safety_result.get('reason', 'Content violates safety guidelines')}",
                    "safety_result": safety_result
                }
        else:
            logger.info("[ROUTER] Skipping safety check (already performed)")
            safety_result = {"is_safe": True, "reason": "Safety check skipped - already performed"}
        
        logger.info("[ROUTER] Safety check passed. Proceeding with workflow.")
        
        # --- Workflow classification ---
        classifier_tool = WorkflowClassifierTool()
        workflow_result = classifier_tool.run({
            "prompt": prompt,
            "style": style
        })
        workflow = workflow_result.get("workflow", "generic")
        
        # --- Parallel personalities and brief generation ---
        personalities_tool = PersonalitiesTool()
        personalities = personalities_tool.run({
            "prompt": prompt,
            "speakers": speakers,
            "style": style
        })
        
        if workflow == "news":
            news_brief_tool = ResearchToolNews(api_key=os.environ.get("PERPLEXITY_API_KEY"))
            brief = news_brief_tool.run(
                prompt=prompt,
                speakers=speakers,
                style=style,
                personalities=personalities
            )
        else:
            brief_tool = ResearchBriefTool()
            brief = brief_tool.run({
                "prompt": prompt,
                "speakers": speakers,
                "style": style,
                "personalities": personalities
            })
        
        enriched_prompt = prompt + (f" Style: {style}." if style else "")
        logger.info(f"[ROUTER] Personalities and brief ready. Workflow='{workflow}', personalities={len(personalities)}, brief={'yes' if brief else 'no'}.")
        research = brief
        logger.info(f"[ROUTER] Skipping ResearcherTool. Using brief as research. Research length={len(research) if research else 0}.")
        word_count = duration * 175
        
        # Script writing agent selection
        logger.info(f"[ROUTER] Selecting script writer for workflow='{workflow}'...")
        
        if workflow == "news":
            script_writer = NewsPodcastScriptWriterTool()
            logger.info("[ROUTER] Using NewsPodcastScriptWriterTool.")
            script = script_writer.run({
                "research": research,
                "personalities": personalities,
                "target_length": word_count,
                "style": style
            })
        elif workflow == "history":
            script_writer = HistoryPodcastScriptWriterTool()
            logger.info("[ROUTER] Using HistoryPodcastScriptWriterTool.")
            script = script_writer.run({
                "research": research,
                "personalities": personalities,
                "target_length": word_count,
                "style": style
            })
        else:
            script_writer = GenericPodcastScriptWriterTool()
            logger.info("[ROUTER] Using GenericPodcastScriptWriterTool.")
            script = script_writer.run({
                "research": research,
                "personalities": personalities,
                "target_length": word_count,
                "style": style
            })
        
        logger.info(f"[ROUTER] Script generation complete. Script length={len(script) if script else 0}.")
        return {
            "workflow": workflow,
            "enriched_prompt": enriched_prompt,
            "personalities": personalities,
            "brief": brief,
            "research": research,
            "script": script,
            "safety_result": safety_result
        }

    async def _arun(self, *args, **kwargs):
        raise NotImplementedError("Async not implemented for WorkflowRouterTool.")

# Usage example (in LangChain agent):
# router_tool = WorkflowRouterTool()
# result = router_tool.run(prompt="AI in news", duration=10, speakers=2, style="News")
# print(result)

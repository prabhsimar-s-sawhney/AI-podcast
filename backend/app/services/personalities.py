from langchain.tools.base import BaseTool
import json
import random
import os
import logging
import openai

logger = logging.getLogger(__name__)
logger.propagate = True

class PersonalitiesTool(BaseTool):
    name: str = "personalities"
    description: str = "Generates unique podcast speaker personalities as a JSON array."

    def _run(self, *args, run_manager=None, **kwargs):
        logger = logging.getLogger(__name__)
        if args and isinstance(args[0], dict):
            tool_input = args[0]
        else:
            tool_input = kwargs
        prompt = tool_input.get("prompt")
        speakers = tool_input.get("speakers", 2)
        style = tool_input.get("style")
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY environment variable not set")
        client = openai.OpenAI(api_key=api_key)
        allowed_male_voices = ["ash", "echo", "verse", "ballad", "onyx"]
        allowed_female_voices = ["alloy", "shimmer", "coral", "fable", "nova", "sage"]
        system_prompt = (
            f"You are an expert podcast producer. The user wants to listen to a podcast about: '{prompt}', the style: '{style}', and the number of speakers: {speakers}. "
            f"Generate a JSON array of {speakers} with unique podcast speaker personalities. Each personality must include: name (first name only), gender (male or female), accent, affect, tone, emotion, pronunciation, pauses, and a personality_brief. "
            f"For each personality, assign a gender to the name. Gender must always be present and be either 'male' or 'female'. Respond ONLY with a JSON array. Do not include any other text."
        )
        personalities = []
        llm_response = None
        try:
            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{"role": "user", "content": system_prompt}],
                temperature=0.7,
                max_tokens=1000
            )
            llm_response = response.choices[0].message.content
            logger.info(f"[PERSONALITIES] LLM response received: {'yes' if llm_response else 'no'}")
            import re
            import ast
            # Clean up LLM response
            llm_response_clean = llm_response.strip() if llm_response else ''
            # If response is multi-line, join lines
            if isinstance(llm_response_clean, str) and '\n' in llm_response_clean:
                llm_response_clean = ''.join([line.strip() for line in llm_response_clean.splitlines()])
            # Try to extract JSON array from response
            try:
                personalities = json.loads(llm_response_clean)
            except Exception:
                match = re.search(r'(\[.*\])', llm_response_clean, re.DOTALL)
                if match:
                    json_str = match.group(1)
                    try:
                        personalities = json.loads(json_str)
                    except Exception:
                        fixed = json_str.replace("'", '"')
                        fixed = re.sub(r',\s*]', ']', fixed)
                        try:
                            personalities = json.loads(fixed)
                        except Exception as e:
                            logger.error(f"[PERSONALITIES] JSON parse error after fixes: {str(e)} | LLM response received: {'yes' if llm_response else 'no'}")
                            personalities = []
                else:
                    logger.error(f"[PERSONALITIES] No JSON array found in LLM response | LLM response received: {'yes' if llm_response else 'no'}")
                    personalities = []
            if not isinstance(personalities, list):
                logger.error(f"[PERSONALITIES] Parsed personalities is not a list | LLM response received: {'yes' if llm_response else 'no'}")
                personalities = []
        except Exception as e:
            logger.error(f"[PERSONALITIES] OpenAI API error: {str(e)} | LLM response received: {'yes' if llm_response else 'no'}")
            personalities = []
        def get_voice_for_gender(gender):
            if gender == "male":
                return random.choice(allowed_male_voices)
            elif gender == "female":
                return random.choice(allowed_female_voices)
            else:
                return random.choice(allowed_male_voices + allowed_female_voices)
        def assign_gender_voice(personality):
            # Always ensure gender is present
            if "gender" not in personality or personality["gender"] not in ["male", "female"]:
                personality["gender"] = random.choice(["male", "female"])
            # Assign a random voice based on gender
            personality["voice"] = get_voice_for_gender(personality["gender"])
            return personality
        personalities = [assign_gender_voice(p) for p in personalities]
        # Ensure only first names are used
        for p in personalities:
            if "name" in p and isinstance(p["name"], str):
                p["name"] = p["name"].split()[0]
        # Log the final personalities JSON including the voice field
        logger.info(f"[PERSONALITIES] Final personalities with voice: {json.dumps(personalities, ensure_ascii=False)}")
        if personalities and isinstance(personalities, list):
            logger.info(f"[PERSONALITIES] Personalities JSON: {json.dumps(personalities, ensure_ascii=False)}")
        else:
            logger.error(f"[PERSONALITIES] Failed to generate personalities JSON | LLM response received: {'yes' if llm_response else 'no'}")
        return personalities

import os
import re
import datetime
import logging
import asyncio
import tiktoken  # Add this import at the top
from app.config.settings import get_openai_client
from app.services.script_generator import generate_script_with_openai, generate_script_with_perplexity
from app.services.notification import notify_client, notify_client_error, notify_client_progress
from app.services.async_tts_service import AsyncTTSService
from app.utils.audio import write_concat_file, run_ffmpeg_concat, speedup_audio
from app.dependencies.db import get_db
from app.models import Podcast, CustomerCredit, Customer
from sqlalchemy.orm import Session
from datetime import datetime
from sqlalchemy import select
from app.db.session import async_session
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.workflow_router import WorkflowRouterTool
from app.services.news_podcast_script_writer import NewsPodcastScriptWriterTool
from app.services.history_podcast_script_writer import HistoryPodcastScriptWriterTool
from app.services.generic_podcast_script_writer import GenericPodcastScriptWriterTool

# Configure logging
logger = logging.getLogger(__name__)
logger.propagate = True

client = get_openai_client()

def split_text_into_chunks(text, max_words=1300):
    # Split text into sentences using regex
    sentence_endings = re.compile(r'(?<=[.!?])\s+')
    sentences = sentence_endings.split(text)
    chunks = []
    current_chunk = []
    current_count = 0

    for sentence in sentences:
        words_in_sentence = len(sentence.split())
        if current_count + words_in_sentence > max_words and current_chunk:
            chunks.append(" ".join(current_chunk).strip())
            current_chunk = [sentence]
            current_count = words_in_sentence
        else:
            current_chunk.append(sentence)
            current_count += words_in_sentence

    if current_chunk:
        chunks.append(" ".join(current_chunk).strip())

    return chunks

def split_text_into_token_chunks(text, max_tokens=1800, model_name="gpt-4o-mini"):
    """
    Splits text into chunks by sentences, each chunk under max_tokens.
    """
    enc = tiktoken.encoding_for_model(model_name)
    # Split text into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    current_chunk = []
    current_tokens = 0

    for sentence in sentences:
        tokens = len(enc.encode(sentence))
        # If adding this sentence would exceed the limit, start a new chunk
        if current_tokens + tokens > max_tokens and current_chunk:
            chunks.append(" ".join(current_chunk).strip())
            current_chunk = [sentence]
            current_tokens = tokens
        else:
            current_chunk.append(sentence)
            current_tokens += tokens

    if current_chunk:
        chunks.append(" ".join(current_chunk).strip())

    return chunks

async def generate_podcast_title(prompt: str, style: str = None) -> str:
    """
    Generate a podcast title using OpenAI (or fallback to prompt).
    """
    try:
        client = get_openai_client()
        system_prompt = "You are an expert podcast producer. Given the following podcast description, generate a catchy, short, and relevant podcast title. Reply with only the title, no extra text."
        user_prompt = prompt
        if style:
            user_prompt += f" Style: {style}."
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=20
        )
        title = response.choices[0].message.content.strip().replace('"', '')
        # Limit to 80 chars
        return title[:80]
    except Exception as e:
        logger.error(f"[TITLE] Error generating podcast title: {str(e)}")
        return prompt[:80]

async def process_podcast(prompt: str, duration: int, file_name: str,
                    intro_path: str = None, outro_path: str = None,
                    api: str = "openai", model: str = "gpt-4.1-nano", speakers: int = 3, style: str = None, db_id: int = None):
    if not db_id:
        logger.error("Error: No podcast ID provided")
        return

    async with async_session() as db:
        try:
            logger.info(f"[PROCESS] Starting podcast processing for db_id={db_id}, prompt='{prompt}', duration={duration}, speakers={speakers}, style={style}")
            # Get the podcast entry
            stmt = select(Podcast).where(Podcast.id == db_id)
            result = await db.execute(stmt)
            podcast = result.scalar_one_or_none()
            if not podcast:
                logger.error(f"Podcast with id {db_id} not found")
                return
            logger.info(f"[PROCESS] Podcast DB entry loaded: id={podcast.id}, file_name={podcast.file_name}")

            # --- AGENT-DRIVEN ENRICHMENT, RESEARCH, AND SCRIPT GENERATION ---
            router_tool = WorkflowRouterTool()
            logger.info(f"[PROCESS] Running WorkflowRouterTool for podcast_id={podcast.id}")
            agent_result = router_tool.run({
                "prompt": prompt,
                "duration": duration,
                "speakers": speakers,
                "style": style,  # Pass style to router
                "skip_safety_check": True  # Safety check already done in API endpoint
            })
            
            # Check if workflow router returned an error
            if agent_result.get("error", False):
                error_msg = agent_result.get("error_message", "Workflow processing failed")
                logger.error(f"[PROCESS] WorkflowRouterTool failed for podcast_id={podcast.id}: {error_msg}")
                podcast.status = "failed"
                await db.commit()
                notify_client_error(file_name, "Content processing failed. Please modify your request and try again.")
                return
                
            logger.info(f"[PROCESS] WorkflowRouterTool completed for podcast_id={podcast.id}")
            workflow = agent_result["workflow"]
            enriched_prompt = agent_result["enriched_prompt"]
            personalities = agent_result["personalities"]
            research = agent_result["research"]
            script = agent_result["script"]

            # --- Extract podcast title from agent_result, research, or script ---
            def extract_title_from_text(text):
                """Try to extract a podcast title from a block of text using common patterns, including research brief lines and first-line quoted titles after a colon."""
                if not text:
                    return None
                lines = text.strip().split('\n')
                # Check first line for colon and quoted title
                first_line = lines[0].strip() if lines else ''
                colon_idx = first_line.find(':')
                if colon_idx != -1:
                    # Look for quoted text after the colon
                    after_colon = first_line[colon_idx+1:]
                    quoted = re.search(r'"([^"]{5,80})"', after_colon)
                    if quoted:
                        return quoted.group(1).strip()
                # Look for a line like: Title: ... or Podcast Title: ...
                title_match = re.search(r"(?:^|\n)\s*(?:Podcast Title|Title)\s*[:\-\u2014]\s*(.+)", text, re.IGNORECASE)
                if title_match:
                    return title_match.group(1).strip().strip('"')
                # Look for a line like: Research brief for podcast Episode: "..."
                research_brief_match = re.search(r'Research brief for podcast Episode:\s*"([^\"]{5,80})"', text, re.IGNORECASE)
                if research_brief_match:
                    return research_brief_match.group(1).strip()
                # Look for a line in quotes at the top
                for line in lines[:3]:
                    quoted = re.match(r'^"([^\"]{5,80})"$', line.strip())
                    if quoted:
                        return quoted.group(1).strip()
                return None

            # Try to extract title from agent_result if present
            title = None
            title_stage = None
            if "title" in agent_result and agent_result["title"]:
                title = agent_result["title"].strip()
                title_stage = "agent_result['title']"
            if not title:
                extracted = extract_title_from_text(research)
                if extracted:
                    title = extracted
                    title_stage = "research"
            if not title:
                extracted = extract_title_from_text(script)
                if extracted:
                    title = extracted
                    title_stage = "script"
            if not title:
                title = await generate_podcast_title(prompt, style)
                title_stage = "fallback_generate_title"
            logger.info(f"[TITLE] Podcast title determined at stage: {title_stage}, value: {title}")
            podcast.title = title[:80] if title else None
            await db.commit()
            logger.info(f"[PROCESS] Podcast title saved: {title}")

            # --- AGENT-DRIVEN ENRICHMENT, RESEARCH, AND SCRIPT GENERATION ---
            router_tool = WorkflowRouterTool()
            logger.info(f"[PROCESS] Running WorkflowRouterTool for podcast_id={podcast.id}")
            agent_result = router_tool.run({
                "prompt": prompt,
                "duration": duration,
                "speakers": speakers,
                "style": style  # Pass style to router
            })
            logger.info(f"[PROCESS] WorkflowRouterTool completed for podcast_id={podcast.id}")
            workflow = agent_result["workflow"]
            enriched_prompt = agent_result["enriched_prompt"]
            personalities = agent_result["personalities"]
            research = agent_result["research"]
            script = agent_result["script"]
            logger.info(f"[PROCESS] Script generated for podcast_id={podcast.id}, workflow={workflow}, personalities={len(personalities)}, script_length={len(script) if script else 0}")
            logger.debug(f"[DEBUG] Raw script before tag removal: {repr(script)[:500]}")

            if not personalities or len(personalities) < speakers:
                logger.error("No valid personalities returned from enrichment step. Aborting podcast generation.")
                podcast.status = "failed"
                await db.commit()
                # Notify client about the error
                notify_client_error(file_name, "Failed to generate speaker personalities for the podcast")
                return

            word_count = duration * 150
            audio_tmp_dir = "static/audio/tmp"
            os.makedirs(audio_tmp_dir, exist_ok=True)
            logger.info(f"[PROCESS] Created/verified audio temp dir: {audio_tmp_dir}")

            # Use agent personalities for TTS
            speakers_list = personalities[:speakers]

            # Update podcast with script
            podcast.final_script = script
            await db.commit()
            logger.info(f"[PROCESS] Podcast DB updated with script for podcast_id={podcast.id}")

            # Remove <think> tags from script for both single and multi-speaker
            script = re.sub(r"<think>.*?</think>", "", script, flags=re.DOTALL).strip()
            logger.debug(f"[DEBUG] Script after <think> tag removal: {repr(script)[:500]}")

            # Parse into speaker blocks
            lines = [line.strip() for line in script.split('\n') if line.strip()]
            speaker_blocks = []
            current_speaker = None
            current_text = []

            # Notify client that we're starting audio synthesis
            notify_client_progress(file_name, "starting_audio_synthesis", {
                "progress": "Processing script for audio synthesis...",
                "message": "Parsing script and preparing for text-to-speech conversion"
            })

            # Log the speaker names and a sample of the script for debugging
            logger.info(f"[DEBUG] Personalities: {[s['name'] for s in speakers_list]}")
            logger.info(f"[DEBUG] First 5 script lines: {lines[:5]}")

            def normalize_name(name):
                return re.sub(r'[^a-zA-Z0-9]', '', name).lower()

            normalized_speakers = {normalize_name(s['name']): s for s in speakers_list}

            for line in lines:
                matched = False
                # Regex to match possible Markdown speaker prefix: **Name**: or *Name*:
                match = re.match(r"^(?:[*_]{0,2})([a-zA-Z0-9 .\'\-]+)(?:[*_]{0,2}):", line)
                if match:
                    speaker_name = match.group(1).strip()
                    norm_name = normalize_name(speaker_name)
                    speaker = normalized_speakers.get(norm_name)
                    if speaker:
                        if current_speaker and current_text:
                            speaker_blocks.append((current_speaker, " ".join(current_text)))
                        current_speaker = speaker
                        # Remove the matched prefix from the line
                        prefix_len = match.end()
                        current_text = [line[prefix_len:].strip()]
                        matched = True
                if not matched and current_speaker:
                    current_text.append(line)

            if current_speaker and current_text:
                speaker_blocks.append((current_speaker, " ".join(current_text)))

            speaker_audio_files = []

            def build_personality_instructions(personality):
                # Exclude name and gender, include all other fields if present
                fields = [
                    ("Accent", personality.get("accent")),
                    ("Affect", personality.get("affect")),
                    ("Tone", personality.get("tone")),
                    ("Emotion", personality.get("emotion")),
                    ("Pronunciation", personality.get("pronunciation")),
                    ("Pauses", personality.get("pauses")),
                ]
                return "\\n".join(f"{k}: {v}" for k, v in fields if v)

            # Use async TTS synthesis for better performance
            try:
                speaker_audio_files = await synthesize_audio_async(
                    speaker_blocks=speaker_blocks,
                    speakers_list=speakers_list,
                    script=script,
                    speakers=speakers,
                    file_name=file_name,
                    audio_tmp_dir=audio_tmp_dir,
                    podcast_id=podcast.id
                )
                
                if not speaker_audio_files:
                    logger.error("[TTS] No audio files were generated during synthesis")
                    podcast.status = "failed"
                    await db.commit()
                    notify_client_error(file_name, "Audio synthesis failed - no audio files generated")
                    return
                    
            except Exception as e:
                logger.error(f"[TTS] Async audio synthesis failed: {str(e)}")
                podcast.status = "failed"
                await db.commit()
                notify_client_error(file_name, f"Audio synthesis failed: {str(e)}")
                return

            # ✅ Concat and speedup
            concat_txt_path = f"{audio_tmp_dir}/{file_name}_concat.txt"
            final_audio_path = f"static/audio/{file_name}"
            sped_audio_path = f"static/audio/{file_name.replace('.mp3', '_sped.mp3')}"

            write_concat_file(speaker_audio_files, concat_txt_path)
            logger.info(f"[AUDIO] Concat file written: {concat_txt_path}")
            run_ffmpeg_concat(concat_txt_path, final_audio_path)
            logger.info(f"[AUDIO] Audio segments concatenated: {final_audio_path}")
            speedup_audio(final_audio_path, sped_audio_path)
            logger.info(f"[AUDIO] Audio speedup complete: {sped_audio_path}")

            logger.info(f"Podcast ready at {sped_audio_path}")

            # Update podcast with final status and audio URL
            podcast.status = "done"
            podcast.completed_at = datetime.utcnow()
            podcast.audio_url = f"/audio/{file_name.replace('.mp3', '_sped.mp3')}"
            logger.info(f"[DB] Podcast status updated to 'done' and audio_url set for podcast_id={podcast.id}")

            # Notify client via WebSocket
            notify_client(file_name=file_name, script=podcast.final_script,
                          audio_url=podcast.audio_url, title=podcast.title)
            logger.info(f"[NOTIFY] Client notified for file_name={file_name}")

            # Deduct credits from customer
            if podcast.customer_id:
                # Get customer directly using customer_id to avoid lazy loading
                stmt = select(Customer).where(Customer.id == podcast.customer_id)
                result = await db.execute(stmt)
                customer = result.scalar_one_or_none()
                if customer:
                    customer.credit_balance -= duration
                    # Create credit history entry
                    credit_history = CustomerCredit(
                        customer_id=customer.id,
                        change=-duration,
                        reason="podcast_generation"
                    )
                    db.add(credit_history)
                    logger.info(f"[CREDITS] Deducted {duration} credits from customer_id={customer.id}")

            await db.commit()
            logger.info(f"[PROCESS] Podcast processing complete for podcast_id={podcast.id}")

        except Exception as e:
            logger.error(f"Error during podcast processing: {str(e)}", exc_info=True)
            if 'podcast' in locals() and podcast:
                podcast.status = "failed"
                await db.commit()
                # Notify client about the error with a user-friendly message
                error_message = "Podcast generation failed"
                if "API" in str(e) or "openai" in str(e).lower() or "perplexity" in str(e).lower():
                    error_message = "AI service temporarily unavailable. Please try again."
                elif "network" in str(e).lower() or "connection" in str(e).lower():
                    error_message = "Network connection issue. Please check your internet and try again."
                elif "timeout" in str(e).lower():
                    error_message = "Request timed out. Please try again with a shorter prompt or duration."
                elif "safety" in str(e).lower() or "violates" in str(e).lower():
                    error_message = "Content violates safety guidelines. Please modify your request and try again."
                else:
                    error_message = "Podcast generation failed. Please try again."
                
                notify_client_error(file_name, error_message)
            # DON'T RAISE - this is a background task, handle errors gracefully
            logger.error(f"[PROCESS] Background task failed for podcast_id={podcast.id if 'podcast' in locals() and podcast else 'unknown'}")
            return

async def synthesize_audio_async(
    speaker_blocks: list,
    speakers_list: list,
    script: str,
    speakers: int,
    file_name: str,
    audio_tmp_dir: str,
    podcast_id: int = None
) -> list:
    """
    Async TTS synthesis with parallel processing for better performance
    """
    try:
        # Send initial TTS status update
        notify_client_progress(file_name, "starting_tts", {
            "progress": "0/0",
            "message": "Initializing audio synthesis..."
        })
        
        tts_service = AsyncTTSService()
        speaker_audio_files = []

        if speakers == 1:
            # Single speaker mode with chunked parallel processing
            fallback_text = script
            if fallback_text:
                max_tokens = 1800
                chunks = split_text_into_token_chunks(fallback_text, max_tokens=max_tokens)
                logger.info(f"[ASYNC_TTS] Single speaker mode: {len(chunks)} chunk(s) to synthesize")
                
                audio_files = await tts_service.synthesize_chunked_segments(
                    text_chunks=chunks,
                    speaker=speakers_list[0],
                    file_name=file_name,
                    audio_tmp_dir=audio_tmp_dir,
                    websocket_file_name=file_name,
                    max_concurrent=2  # Limit concurrent requests for chunked mode
                )
                speaker_audio_files.extend(audio_files)
                
        elif speaker_blocks:
            # Multi-speaker mode with parallel processing
            logger.info(f"[ASYNC_TTS] Multi-speaker mode: {len(speaker_blocks)} blocks to synthesize")
            
            audio_files = await tts_service.synthesize_parallel_segments(
                speaker_blocks=speaker_blocks,
                file_name=file_name,
                audio_tmp_dir=audio_tmp_dir,
                podcast_id=podcast_id,
                websocket_file_name=file_name,
                max_concurrent=3  # Limit concurrent requests to respect rate limits
            )
            speaker_audio_files.extend(audio_files)
            
        else:
            # Fallback for when no speaker blocks are found
            logger.warning("[ASYNC_TTS] No speaker blocks found. Using fallback single-speaker synthesis")
            if script and script.strip():
                audio_files = await tts_service.synthesize_chunked_segments(
                    text_chunks=[script],
                    speaker=speakers_list[0],
                    file_name=file_name,
                    audio_tmp_dir=audio_tmp_dir,
                    websocket_file_name=file_name,
                    max_concurrent=1
                )
                speaker_audio_files.extend(audio_files)
        
        # Send completion status
        notify_client_progress(file_name, "tts_complete", {
            "progress": f"{len(speaker_audio_files)}/{len(speaker_audio_files)}",
            "message": "Audio synthesis completed, assembling final podcast..."
        })
        
        logger.info(f"[ASYNC_TTS] Synthesis completed. Generated {len(speaker_audio_files)} audio files")
        return speaker_audio_files
        
    except Exception as e:
        logger.error(f"[ASYNC_TTS] Async synthesis failed: {str(e)}")
        raise

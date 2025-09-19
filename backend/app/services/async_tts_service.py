import asyncio
import logging
import os
from typing import List, Tuple, Dict, Any
from app.config.settings import get_async_openai_client
from app.services.notification import notify_client

logger = logging.getLogger(__name__)

class AsyncTTSService:
    """Async TTS service for parallel audio synthesis"""
    
    def __init__(self):
        self.client = get_async_openai_client()
        
    def build_personality_instructions(self, personality: Dict[str, Any]) -> str:
        """Build personality instructions string from personality dict"""
        fields = [
            ("Accent", personality.get("accent")),
            ("Affect", personality.get("affect")),
            ("Tone", personality.get("tone")),
            ("Emotion", personality.get("emotion")),
            ("Pronunciation", personality.get("pronunciation")),
            ("Pauses", personality.get("pauses")),
        ]
        return "\\n".join(f"{k}: {v}" for k, v in fields if v)
    
    def build_base_instructions(self) -> str:
        """Build base TTS instructions"""
        return (
            "Speak fast, with clear intonation.\\n"
            "Don't read any word at the beginning of a sentence if it is followed by a colon, eg. 'James:'\\n"
            "Don't read anything that is mentioned inside square brackets.\\n"
            "Use voice modulation as appropriate for the text that is being read.\\n"
            "Speak as fast as you can.\\n"
            "Add pauses at the end or beginning of the sentences as appropriate.\\n"
            "Don't read section numbers that are mentioned like '1."
        )
    
    async def synthesize_single_segment(
        self, 
        speaker: Dict[str, Any], 
        text: str, 
        segment_index: int,
        file_name: str,
        audio_tmp_dir: str
    ) -> str:
        """Synthesize a single audio segment"""
        try:
            if not text.strip():
                logger.warning(f"[ASYNC_TTS] Skipping empty text for segment {segment_index}, speaker '{speaker['name']}'")
                return None
                
            logger.info(f"[ASYNC_TTS] Synthesizing segment {segment_index} for speaker '{speaker['name']}' (length={len(text)})")
            
            # Build instructions
            base_instructions = self.build_base_instructions()
            personality_instructions = self.build_personality_instructions(speaker)
            full_instructions = base_instructions + "\\n" + personality_instructions
            
            # Create TTS request
            async with self.client.audio.speech.with_streaming_response.create(
                model="gpt-4o-mini-tts",
                voice=speaker["voice"],
                input=text,
                instructions=full_instructions
            ) as response:
                # Save to file
                segment_path = f"{audio_tmp_dir}/{file_name}_{segment_index}_{speaker['name']}.mp3"
                with open(segment_path, "wb") as f:
                    async for chunk in response.iter_bytes(chunk_size=8192):
                        f.write(chunk)
                
                logger.info(f"[ASYNC_TTS] Audio segment saved: {segment_path}")
                return segment_path
                
        except Exception as e:
            logger.error(f"[ASYNC_TTS] Error synthesizing segment {segment_index}: {str(e)}")
            raise
    
    async def synthesize_parallel_segments(
        self,
        speaker_blocks: List[Tuple[Dict[str, Any], str]],
        file_name: str,
        audio_tmp_dir: str,
        podcast_id: int = None,
        websocket_file_name: str = None,
        max_concurrent: int = 3
    ) -> List[str]:
        """
        Synthesize multiple speaker blocks in parallel with controlled concurrency
        """
        try:
            logger.info(f"[ASYNC_TTS] Starting parallel synthesis of {len(speaker_blocks)} segments (max_concurrent={max_concurrent})")
            
            # Create semaphore to limit concurrent requests (OpenAI rate limits)
            semaphore = asyncio.Semaphore(max_concurrent)
            
            async def synthesize_with_semaphore(speaker, text, idx):
                async with semaphore:
                    # Send progress update if websocket available
                    if websocket_file_name:
                        try:
                            await asyncio.create_task(
                                self._send_progress_update(
                                    websocket_file_name, 
                                    idx + 1, 
                                    len(speaker_blocks), 
                                    speaker["name"]
                                )
                            )
                        except Exception as e:
                            logger.warning(f"[ASYNC_TTS] Failed to send progress update: {e}")
                    
                    return await self.synthesize_single_segment(
                        speaker, text, idx, file_name, audio_tmp_dir
                    )
            
            # Create tasks for all segments
            tasks = [
                synthesize_with_semaphore(speaker, text, idx)
                for idx, (speaker, text) in enumerate(speaker_blocks)
            ]
            
            # Execute all tasks in parallel
            audio_files = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter out None results and exceptions
            valid_audio_files = []
            for i, result in enumerate(audio_files):
                if isinstance(result, Exception):
                    logger.error(f"[ASYNC_TTS] Task {i} failed: {result}")
                    raise result
                elif result is not None:
                    valid_audio_files.append(result)
            
            logger.info(f"[ASYNC_TTS] Parallel synthesis completed. Generated {len(valid_audio_files)} audio files")
            return valid_audio_files
            
        except Exception as e:
            logger.error(f"[ASYNC_TTS] Parallel synthesis failed: {str(e)}")
            raise
    
    async def synthesize_chunked_segments(
        self,
        text_chunks: List[str],
        speaker: Dict[str, Any],
        file_name: str,
        audio_tmp_dir: str,
        websocket_file_name: str = None,
        max_concurrent: int = 2
    ) -> List[str]:
        """
        Synthesize multiple text chunks for a single speaker in parallel
        """
        try:
            logger.info(f"[ASYNC_TTS] Starting chunked synthesis of {len(text_chunks)} chunks for speaker '{speaker['name']}'")
            
            semaphore = asyncio.Semaphore(max_concurrent)
            
            async def synthesize_chunk_with_semaphore(chunk, idx):
                async with semaphore:
                    if websocket_file_name:
                        try:
                            await asyncio.create_task(
                                self._send_progress_update(
                                    websocket_file_name, 
                                    idx + 1, 
                                    len(text_chunks), 
                                    speaker["name"],
                                    chunk_mode=True
                                )
                            )
                        except Exception as e:
                            logger.warning(f"[ASYNC_TTS] Failed to send progress update: {e}")
                    
                    return await self.synthesize_single_segment(
                        speaker, chunk, idx, f"{file_name}_chunk", audio_tmp_dir
                    )
            
            tasks = [
                synthesize_chunk_with_semaphore(chunk, idx)
                for idx, chunk in enumerate(text_chunks)
            ]
            
            audio_files = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter results
            valid_audio_files = []
            for i, result in enumerate(audio_files):
                if isinstance(result, Exception):
                    logger.error(f"[ASYNC_TTS] Chunk task {i} failed: {result}")
                    raise result
                elif result is not None:
                    valid_audio_files.append(result)
            
            logger.info(f"[ASYNC_TTS] Chunked synthesis completed. Generated {len(valid_audio_files)} audio files")
            return valid_audio_files
            
        except Exception as e:
            logger.error(f"[ASYNC_TTS] Chunked synthesis failed: {str(e)}")
            raise
    
    async def _send_progress_update(
        self, 
        file_name: str, 
        current: int, 
        total: int, 
        speaker_name: str,
        chunk_mode: bool = False
    ):
        """Send progress update via websocket"""
        try:
            status_type = "synthesizing_chunks" if chunk_mode else "synthesizing_speakers"
            # Use asyncio to run the sync notify_client function
            await asyncio.get_event_loop().run_in_executor(
                None,
                notify_client,
                file_name,
                None,  # script
                None,  # audio_url
                None,  # title
                {
                    "status": status_type,
                    "progress": f"{current}/{total}",
                    "current_speaker": speaker_name,
                    "percentage": round((current / total) * 100)
                }
            )
        except Exception as e:
            logger.warning(f"[ASYNC_TTS] Failed to send progress update: {e}")

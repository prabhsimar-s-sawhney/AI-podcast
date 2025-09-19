import datetime
import logging
from fastapi import APIRouter, BackgroundTasks, WebSocket, WebSocketDisconnect, status, Depends, HTTPException, Query
from app.services.podcast_processor import process_podcast
from app.services.safety_checker import SafetyCheckerTool
from app.utils.websocket import active_connections, is_origin_allowed
from app.utils.error_handler import ErrorHandler
from sqlalchemy.orm import Session
from app.models import Podcast, Customer
from app.dependencies.db import get_db
from app.utils.auth import get_current_user
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import select
from typing import Optional

# Configure logging
logger = logging.getLogger(__name__)
logger.propagate = True

class PodcastRequest(BaseModel):
    prompt: str
    duration: int
    intro_path: Optional[str] = None
    outro_path: Optional[str] = None
    api: str = "openai"
    model: str = "gpt-4.1-nano"
    speakers: int = 3
    style: Optional[str] = None  # Added style field

router = APIRouter()

@router.post("/api/podcast", response_model=None)
async def create_podcast(
    data: PodcastRequest,
    background_tasks: BackgroundTasks,
    current_user: Customer = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"Received podcast creation request: prompt='{data.prompt}', duration={data.duration}, speakers={data.speakers}, style={data.style}, user_id={current_user.id}")
    
    # Check if user has enough credits
    if current_user.credit_balance < data.duration:
        logger.warning(f"User {current_user.id} has insufficient credits: {current_user.credit_balance} < {data.duration}")
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Insufficient credits. You need {data.duration} credits for a {data.duration}-minute podcast. Your current balance is {current_user.credit_balance} credits."
        )

    # --- Safety check (BEFORE any database operations) ---
    logger.info(f"[CREATE_PODCAST] Running safety check for user {current_user.id}...")
    safety_checker = SafetyCheckerTool()
    safety_result = safety_checker.run({
        "prompt": data.prompt,
        "style": data.style
    })
    
    if not safety_result.get("is_safe", False):
        logger.warning(f"[CREATE_PODCAST] Safety check failed for user {current_user.id}: {safety_result.get('reason', 'Unknown safety violation')}")
        # Use ErrorHandler to raise a proper safety violation error (NO database operations have occurred)
        ErrorHandler.log_and_raise_safe_error(
            error=Exception(f"Safety violation: {safety_result.get('reason', 'Content violates safety guidelines')}"),
            error_type="safety_violation",
            status_code=status.HTTP_400_BAD_REQUEST,
            context="podcast_creation_safety_check",
            user_id=current_user.id
        )
    
    logger.info(f"[CREATE_PODCAST] Safety check passed for user {current_user.id}. Proceeding with podcast creation.")

    # --- Database operations (only after safety check passes) ---
    try:
        sanitized_prompt = "".join(c if c.isalnum() or c.isspace() else "_" for c in data.prompt[:30]).strip().replace(" ", "_")
        timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        file_name = f"{sanitized_prompt}_{timestamp}.mp3"
        logger.info(f"Generated file name for podcast: {file_name}")

        # Create podcast entry with authenticated user's ID (only after safety check passes)
        podcast = Podcast(
            prompt=data.prompt,
            file_name=file_name,
            audio_url=f"/audio/{file_name}",  # Set initial audio URL
            status="processing",
            model_used=data.model,
            customer_id=current_user.id,  # Use the authenticated user's ID
            created_at=datetime.datetime.utcnow()
        )
        logger.info(f"Creating Podcast DB entry for user {current_user.id} with file_name {file_name}")
        db.add(podcast)
        await db.commit()
        await db.refresh(podcast)
        logger.info(f"Podcast DB entry created with ID {podcast.id}")

        # Pass the podcast.id to the background task
        logger.info(f"Adding background task for podcast processing: podcast_id={podcast.id}")
        background_tasks.add_task(
            process_podcast,
            prompt=data.prompt,
            duration=data.duration,
            file_name=file_name,
            intro_path=data.intro_path,
            outro_path=data.outro_path,
            api=data.api,
            model=data.model,
            speakers=data.speakers,
            style=data.style,  # Pass style to processor
            db_id=podcast.id  # Pass the ID here
        )
        logger.info(f"Podcast generation started for podcast_id={podcast.id}, file_name={file_name}")
        return {
            "message": "Podcast generation started",
            "file_name": file_name,
            "podcast_id": podcast.id
        }
    except Exception as e:
        logger.error(f"Error creating podcast: {str(e)}", exc_info=True)
        await db.rollback()
        ErrorHandler.log_and_raise_safe_error(
            error=e,
            error_type="podcast_creation",
            context="create_podcast",
            user_id=current_user.id
        )

@router.websocket("/ws/notify")
async def websocket_endpoint(websocket: WebSocket):
    client_id = id(websocket)
    origin = websocket.headers.get('origin')
    
    logger.info(f"WebSocket connection attempt from client {client_id} with origin: {origin}")
    
    if not origin or not is_origin_allowed(origin):
        logger.warning(f"WebSocket connection rejected for client {client_id} - Invalid origin: {origin}")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        await websocket.accept()
        logger.info(f"WebSocket connection accepted for client {client_id}")

        # Wait for the first message with file_name
        try:
            data = await websocket.receive_json()
            file_name = data.get("file_name")
            
            if not file_name:
                logger.error(f"WebSocket client {client_id} did not provide file_name")
                await websocket.close()
                return
                
            logger.info(f"WebSocket client {client_id} registered for file: {file_name}")
            active_connections[file_name] = websocket
            
            try:
                while True:
                    message = await websocket.receive_text()
                    logger.debug(f"Received message from client {client_id} for file {file_name}: {message}")
            except WebSocketDisconnect:
                logger.info(f"WebSocket client {client_id} disconnected normally")
            except Exception as e:
                logger.error(f"WebSocket error for client {client_id}: {str(e)}", exc_info=True)
            finally:
                if file_name in active_connections:
                    logger.info(f"Removing WebSocket connection for file {file_name}")
                    del active_connections[file_name]
        except Exception as e:
            logger.error(f"Error receiving initial WebSocket message: {str(e)}", exc_info=True)
            await websocket.close()
                
    except Exception as e:
        logger.error(f"Unexpected error in WebSocket endpoint for client {client_id}: {str(e)}", exc_info=True)
        try:
            await websocket.close()
        except:
            pass

@router.get("/api/podcast/{file_name}/script")
async def get_podcast_script(
    file_name: str,
    current_user: Customer = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        # Get the podcast entry
        stmt = select(Podcast).where(
            Podcast.file_name == file_name,
            Podcast.customer_id == current_user.id
        )
        result = await db.execute(stmt)
        podcast = result.scalar_one_or_none()
        
        if not podcast:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Podcast not found"
            )
            
        return {
            "script": podcast.final_script
        }
    except Exception as e:
        logger.error(f"Error fetching podcast script: {str(e)}", exc_info=True)
        ErrorHandler.log_and_raise_safe_error(
            error=e,
            error_type="script_fetch",
            context="get_podcast_script"
        )

@router.get("/api/podcast/mine")
async def list_my_podcasts(
    current_user: Customer = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        stmt = select(Podcast).where(
            Podcast.customer_id == current_user.id,
            Podcast.status == "done"
        ).order_by(Podcast.created_at.desc())
        result = await db.execute(stmt)
        podcasts = result.scalars().all()
        return [
            {
                "id": p.id,
                "title": p.title,
                "prompt": p.prompt,
                "audio_url": p.audio_url,
                "file_name": p.file_name,
                "play_count": p.play_count or 0,
                "created_at": p.created_at,
                "status": p.status,
                "model_used": p.model_used,
                "duration": None,  # Optionally add if stored
            }
            for p in podcasts
        ]
    except Exception as e:
        logger.error(f"Error listing podcasts: {str(e)}", exc_info=True)
        ErrorHandler.log_and_raise_safe_error(
            error=e,
            error_type="podcast_list",
            context="list_my_podcasts",
            user_id=current_user.id
        )

@router.post("/api/podcast/{podcast_id}/play")
async def increment_play_count(
    podcast_id: int,
    db: AsyncSession = Depends(get_db)
):
    try:
        stmt = select(Podcast).where(Podcast.id == podcast_id)
        result = await db.execute(stmt)
        podcast = result.scalar_one_or_none()
        if not podcast:
            raise HTTPException(status_code=404, detail="Podcast not found")
        podcast.play_count = (podcast.play_count or 0) + 1
        await db.commit()
        return {"play_count": podcast.play_count}
    except Exception as e:
        logger.error(f"Error incrementing play count: {str(e)}", exc_info=True)
        ErrorHandler.log_and_raise_safe_error(
            error=e,
            error_type="podcast_play",
            context="increment_play_count"
        )

@router.get("/api/podcast/top")
async def get_top_podcasts(db: AsyncSession = Depends(get_db)):
    try:
        # Order by play_count desc (nulls last), then by created_at desc
        stmt = select(Podcast).where(Podcast.status == "done").order_by(
            Podcast.play_count.desc().nulls_last(), 
            Podcast.created_at.desc()
        ).limit(10)
        result = await db.execute(stmt)
        podcasts = result.scalars().all()
        return [
            {
                "id": p.id,
                "title": p.title,
                "prompt": p.prompt,
                "audio_url": p.audio_url,
                "file_name": p.file_name,
                "play_count": p.play_count or 0,
                "created_at": p.created_at,
                "status": p.status,
                "model_used": p.model_used,
                "duration": None,  # Optionally add if stored
            }
            for p in podcasts
        ]
    except Exception as e:
        logger.error(f"Error fetching top podcasts: {str(e)}", exc_info=True)
        ErrorHandler.log_and_raise_safe_error(
            error=e,
            error_type="top_podcasts",
            context="get_top_podcasts"
        )
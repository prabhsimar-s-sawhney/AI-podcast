import asyncio
import logging
from app.utils.websocket import active_connections, loop

logger = logging.getLogger(__name__)
logger.propagate = True

# Define a fallback WebSocketDisconnect exception for environments where fastapi is not available
class WebSocketDisconnect(Exception):
    pass


def notify_client(file_name: str, script: str, audio_url: str, title: str = None, extra_data: dict = None):
    websocket = active_connections.get(file_name)
    if not websocket:
        logger.warning(f"No active WebSocket connection found for file: {file_name}")
        return

    logger.info(f"Sending notification for file: {file_name}")

    async def send_and_close():
        try:
            message = {
                "status": "ready",
                "file_name": file_name,
                "script": script,
                "audio_url": audio_url,
                "title": title
            }
            
            # Add extra data if provided (for progress updates, etc.)
            if extra_data:
                message.update(extra_data)
                
            await websocket.send_json(message)
            logger.info(f"Successfully sent notification for file: {file_name}")
            
            # Only close connection if this is a final status (not progress update)
            if not extra_data or extra_data.get("status") == "ready":
                await websocket.close()
                logger.info(f"Closed WebSocket connection for file: {file_name}")
        except WebSocketDisconnect:
            logger.info(f"WebSocket client already disconnected for file: {file_name}")
        except Exception as e:
            logger.error(f"Error sending WebSocket notification for file {file_name}: {str(e)}", exc_info=True)

    asyncio.run_coroutine_threadsafe(send_and_close(), loop)


def notify_client_progress(file_name: str, status: str, progress_data: dict):
    """Send progress update to client without closing connection"""
    websocket = active_connections.get(file_name)
    if not websocket:
        logger.warning(f"No active WebSocket connection found for file: {file_name}")
        return

    logger.debug(f"Sending progress update for file: {file_name}, status: {status}")

    async def send_progress():
        try:
            message = {
                "status": status,
                "file_name": file_name,
                **progress_data
            }
            await websocket.send_json(message)
            logger.debug(f"Successfully sent progress update for file: {file_name}")
        except WebSocketDisconnect:
            logger.info(f"WebSocket client already disconnected for file: {file_name}")
        except Exception as e:
            logger.error(f"Error sending WebSocket progress update for file {file_name}: {str(e)}", exc_info=True)

    asyncio.run_coroutine_threadsafe(send_progress(), loop)


def notify_client_error(file_name: str, error_message: str):
    """Notify client about podcast generation failure"""
    websocket = active_connections.get(file_name)
    if not websocket:
        logger.warning(f"No active WebSocket connection found for file: {file_name}")
        return

    logger.info(f"Sending error notification for file: {file_name}")

    async def send_error_and_close():
        try:
            await websocket.send_json({
                "status": "error",
                "file_name": file_name,
                "error": error_message
            })
            logger.info(f"Successfully sent error notification for file: {file_name}")
            await websocket.close()
            logger.info(f"Closed WebSocket connection for file: {file_name}")
        except WebSocketDisconnect:
            logger.info(f"WebSocket client already disconnected for file: {file_name}")
        except Exception as e:
            logger.error(f"Error sending WebSocket error notification for file {file_name}: {str(e)}", exc_info=True)

    asyncio.run_coroutine_threadsafe(send_error_and_close(), loop)
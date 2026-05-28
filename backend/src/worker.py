"""
Async Task Worker.

Listens to the Redis `cv_task_queue`, pops tasks, and runs the CrewAI pipeline.
Designed to be run as a standalone process (e.g., `python -m src.worker`).
"""

import asyncio
import json
import logging
import sys

import redis.asyncio as aioredis

from src.core.config import get_settings
from src.repositories.task_repository import RedisTaskRepository
from src.services.crew import CVTailorCrew

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("worker")


async def run_worker() -> None:
    settings = get_settings()
    logger.info("Initializing Redis connection...")
    
    redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)
    task_repo = RedisTaskRepository(redis_client, ttl_seconds=settings.task_ttl_seconds)
    crew_service = CVTailorCrew()
    
    logger.info("Worker started. Listening to 'cv_task_queue'...")
    
    try:
        while True:
            # Block until an item is available in the queue
            result = await redis_client.blpop(["cv_task_queue"], timeout=0)
            if not result:
                continue
            
            queue_name, item = result
            
            try:
                payload = json.loads(item)
                task_id = payload["task_id"]
                cv_text = payload["cv_text"]
                jd_text = payload["jd_text"]
                
                logger.info(f"Picked up task_id: {task_id}")
                
                # Update progress to 10% indicating pipeline start
                await task_repo.update_progress(task_id, 10)
                
                logger.info(f"Running CrewAI pipeline for task_id: {task_id}")
                # We do this synchronously in the current thread. 
                # Since crewai uses sync calls under the hood by default, we can offload to a thread if needed.
                # CrewAI uses litellm which is mostly sync.
                # To prevent blocking the asyncio event loop for Redis health checks, we run it in a thread.
                cv_result = await asyncio.to_thread(crew_service.run_pipeline, cv_text, jd_text)
                
                logger.info(f"Pipeline completed successfully for task_id: {task_id}")
                await task_repo.complete_task(task_id, cv_result)
                
            except json.JSONDecodeError:
                logger.error("Failed to decode JSON payload from queue.")
            except KeyError as e:
                logger.error(f"Missing required key in payload: {e}")
            except Exception as e:
                logger.error(f"Error processing task {task_id if 'task_id' in locals() else 'UNKNOWN'}: {str(e)}")
                if 'task_id' in locals():
                    await task_repo.fail_task(task_id, str(e))
                
    except asyncio.CancelledError:
        logger.info("Worker shutting down gracefully...")
    finally:
        await redis_client.close()

if __name__ == "__main__":
    try:
        asyncio.run(run_worker())
    except KeyboardInterrupt:
        logger.info("Worker stopped by user.")

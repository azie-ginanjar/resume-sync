"""
Dependency Injection providers for the FastAPI application.

All repository and service singletons are wired here and exposed
as FastAPI Depends() callables for clean DI across route handlers.
"""

from functools import lru_cache
from typing import Annotated

import redis.asyncio as aioredis
from fastapi import Depends

from src.core.config import Settings, get_settings


@lru_cache
def get_redis_client() -> aioredis.Redis:
    """
    Returns a singleton async Redis client.
    The connection is managed per-process via lru_cache.
    """
    settings = get_settings()
    return aioredis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
    )


# Type alias for cleaner injection signatures in route handlers.
SettingsDep = Annotated[Settings, Depends(get_settings)]
RedisDep = Annotated[aioredis.Redis, Depends(get_redis_client)]

from src.repositories.credit_repository import RedisCreditRepository
from src.repositories.task_repository import RedisTaskRepository
from src.domain.interfaces import CreditRepository, TaskRepository

def get_credit_repository(redis: RedisDep) -> CreditRepository:
    return RedisCreditRepository(redis)

def get_task_repository(redis: RedisDep, settings: SettingsDep) -> TaskRepository:
    return RedisTaskRepository(redis, ttl_seconds=settings.task_ttl_seconds)

CreditRepoDep = Annotated[CreditRepository, Depends(get_credit_repository)]
TaskRepoDep = Annotated[TaskRepository, Depends(get_task_repository)]

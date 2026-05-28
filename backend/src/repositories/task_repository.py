"""
Redis Task Repository.

Manages the `task:{task_id}` keyspace (Redis Hash) for async job state.
"""

import json

import redis.asyncio as aioredis

from src.domain.interfaces import TaskRepository
from src.domain.models import ATSDocumentPayload, TaskStatusResponse


_TASK_KEY = "task:{task_id}"
_DEFAULT_TTL = 3600


class RedisTaskRepository(TaskRepository):
    """Redis-backed implementation of TaskRepository."""

    def __init__(self, client: aioredis.Redis, ttl_seconds: int = _DEFAULT_TTL) -> None:
        self._client = client
        self._ttl = ttl_seconds

    def _key(self, task_id: str) -> str:
        return _TASK_KEY.format(task_id=task_id)

    async def create_task(self, task_id: str) -> None:
        key = self._key(task_id)
        await self._client.hset(key, mapping={"status": "processing", "progress": "0"})
        await self._client.expire(key, self._ttl)

    async def enqueue_task(self, task_id: str, cv_text: str, jd_text: str) -> None:
        payload = {
            "task_id": task_id,
            "cv_text": cv_text,
            "jd_text": jd_text,
        }
        await self._client.rpush("cv_task_queue", json.dumps(payload))

    async def update_progress(self, task_id: str, progress: int) -> None:
        key = self._key(task_id)
        await self._client.hset(key, "progress", str(progress))

    async def complete_task(self, task_id: str, result: ATSDocumentPayload) -> None:
        key = self._key(task_id)
        await self._client.hset(
            key,
            mapping={
                "status": "completed",
                "progress": "100",
                "result": result.model_dump_json(),
            },
        )
        await self._client.expire(key, self._ttl)

    async def fail_task(self, task_id: str, error: str) -> None:
        key = self._key(task_id)
        await self._client.hset(key, mapping={"status": "failed", "error": error})
        await self._client.expire(key, self._ttl)

    async def get_task_status(self, task_id: str) -> TaskStatusResponse | None:
        key = self._key(task_id)
        data: dict[str, str] = await self._client.hgetall(key)
        if not data:
            return None
        result: ATSDocumentPayload | None = None
        if raw_result := data.get("result"):
            result = ATSDocumentPayload.model_validate(json.loads(raw_result))
        return TaskStatusResponse(
            status=data.get("status", "processing"),
            progress=int(data.get("progress", 0)),
            result=result,
            error=data.get("error"),
        )

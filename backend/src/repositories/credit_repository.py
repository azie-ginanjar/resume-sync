"""
Redis Credit Repository.

Manages the `user:{user_id}:credits` keyspace with atomic Lua operations.
"""

import redis.asyncio as aioredis

from src.domain.exceptions import InsufficientCreditsError
from src.domain.interfaces import CreditRepository

_CREDIT_KEY = "user:{user_id}:credits"

# Atomic check-and-decrement Lua script. Returns -1 if balance is 0.
_DEDUCT_SCRIPT = """
local key = KEYS[1]
local current = redis.call('GET', key)
if current == false or tonumber(current) <= 0 then
    return -1
end
return redis.call('DECRBY', key, 1)
"""


class RedisCreditRepository(CreditRepository):
    """Redis-backed implementation of CreditRepository with atomic operations."""

    def __init__(self, client: aioredis.Redis) -> None:
        self._client = client

    def _key(self, user_id: str) -> str:
        return _CREDIT_KEY.format(user_id=user_id)

    async def get_balance(self, user_id: str) -> int:
        raw = await self._client.get(self._key(user_id))
        return int(raw) if raw is not None else 0

    async def deduct_credit(self, user_id: str) -> int:
        result: int = await self._client.eval(  # type: ignore[attr-defined]
            _DEDUCT_SCRIPT, 1, self._key(user_id)
        )
        if result == -1:
            raise InsufficientCreditsError(user_id)
        return int(result)

    async def add_credits(self, user_id: str, amount: int) -> int:
        new_balance: int = await self._client.incrby(self._key(user_id), amount)
        return new_balance

from abc import ABC, abstractmethod
from typing import Any, Optional
from fastapi import Request


class CacheBackend(ABC):
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]: ...

    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int | None = None) -> None: ...

    @abstractmethod
    async def delete(self, key: str) -> None: ...


async def get_cache(request: Request) -> CacheBackend:
    return request.app.state.cache


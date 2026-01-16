"""
Mythology Gaming API - Redis Cache Manager
Provides fast caching for character states and API responses
"""
import logging
import json
from typing import Optional, Any, Dict, List
from datetime import timedelta

from redis.asyncio import Redis
from redis.asyncio.connection import ConnectionPool

from config.settings import get_settings
from config.logging_config import LOGGER_DB

logger = logging.getLogger(LOGGER_DB)


class RedisConnection:
    """
    Manages Redis cache connections and provides caching operations
    """
    
    def __init__(
        self, 
        host: str, 
        port: int, 
        db: int,
        key_prefix: str,
        default_ttl: int
    ):
        self.host = host
        self.port = port
        self.db = db
        self.key_prefix = key_prefix
        self.default_ttl = default_ttl
        self._client: Optional[Redis] = None
    
    async def connect(self) -> None:
        """Establish connection to Redis"""
        self._client = Redis(
            host=self.host,
            port=self.port,
            db=self.db,
            decode_responses=True
        )
        # Verify connection
        await self._client.ping()
        logger.info(f"Connected to Redis at {self.host}:{self.port} (db: {self.db})")
    
    async def close(self) -> None:
        """Close the Redis connection"""
        if self._client:
            await self._client.close()
            logger.info("Redis connection closed")
    
    def _make_key(self, key: str) -> str:
        """Create a prefixed key for namespace isolation"""
        return f"{self.key_prefix}{key}"
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get a value from cache
        
        Args:
            key: Cache key (without prefix)
        
        Returns:
            Cached value or None if not found
        """
        if not self._client:
            return None
        
        full_key = self._make_key(key)
        value = await self._client.get(full_key)
        
        if value:
            logger.debug(f"Cache HIT: {key}")
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        else:
            logger.debug(f"Cache MISS: {key}")
            return None
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        ttl: Optional[int] = None
    ) -> None:
        """
        Set a value in cache
        
        Args:
            key: Cache key (without prefix)
            value: Value to cache (will be JSON serialized)
            ttl: Time-to-live in seconds (defaults to default_ttl)
        """
        if not self._client:
            return
        
        full_key = self._make_key(key)
        ttl = ttl or self.default_ttl
        
        if not isinstance(value, str):
            value = json.dumps(value)
        
        await self._client.setex(full_key, ttl, value)
        logger.debug(f"Cached: {key} (TTL: {ttl}s)")
    
    async def delete(self, key: str) -> None:
        """Delete a key from cache"""
        if not self._client:
            return
        
        full_key = self._make_key(key)
        await self._client.delete(full_key)
        logger.debug(f"Deleted from cache: {key}")
    
    async def exists(self, key: str) -> bool:
        """Check if a key exists in cache"""
        if not self._client:
            return False
        
        full_key = self._make_key(key)
        return await self._client.exists(full_key) > 0
    
    async def get_or_set(
        self, 
        key: str, 
        factory: callable,
        ttl: Optional[int] = None
    ) -> Any:
        """
        Get value from cache or compute and cache it
        
        Args:
            key: Cache key
            factory: Async function to compute value if not cached
            ttl: Optional TTL override
        
        Returns:
            Cached or computed value
        """
        value = await self.get(key)
        if value is None:
            value = await factory()
            await self.set(key, value, ttl)
        return value
    
    # Character-specific cache methods
    
    async def get_character(self, character_id: str) -> Optional[Dict[str, Any]]:
        """Get cached character data"""
        return await self.get(f"character:{character_id}")
    
    async def set_character(
        self, 
        character_id: str, 
        data: Dict[str, Any],
        ttl: Optional[int] = None
    ) -> None:
        """Cache character data"""
        await self.set(f"character:{character_id}", data, ttl)
    
    async def invalidate_character(self, character_id: str) -> None:
        """Invalidate cached character data"""
        await self.delete(f"character:{character_id}")
    
    # Session-specific cache methods
    
    async def get_session_state(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get cached session state"""
        return await self.get(f"session:{session_id}")
    
    async def set_session_state(
        self, 
        session_id: str, 
        data: Dict[str, Any],
        ttl: Optional[int] = None
    ) -> None:
        """Cache session state"""
        await self.set(f"session:{session_id}", data, ttl)
    
    async def invalidate_session(self, session_id: str) -> None:
        """Invalidate cached session state"""
        await self.delete(f"session:{session_id}")
    
    # Dharma-specific cache methods
    
    async def get_dharma_decision(
        self, 
        action_type: str, 
        context_hash: str
    ) -> Optional[Dict[str, Any]]:
        """Get cached dharma decision result"""
        return await self.get(f"dharma:{action_type}:{context_hash}")
    
    async def set_dharma_decision(
        self, 
        action_type: str, 
        context_hash: str,
        result: Dict[str, Any],
        ttl: int = 300  # 5 minute TTL for dharma decisions
    ) -> None:
        """Cache dharma decision result"""
        await self.set(f"dharma:{action_type}:{context_hash}", result, ttl)


# Connection singleton
_redis_connection: Optional[RedisConnection] = None


async def get_redis_connection() -> RedisConnection:
    """
    Get or create the Redis connection singleton
    """
    global _redis_connection
    
    if _redis_connection is None:
        settings = get_settings()
        _redis_connection = RedisConnection(
            host=settings.redis.host,
            port=settings.redis.port,
            db=settings.redis.db,
            key_prefix=settings.redis.key_prefix,
            default_ttl=settings.redis.cache_ttl
        )
        await _redis_connection.connect()
    
    return _redis_connection


async def init_redis_connection() -> RedisConnection:
    """Initialize Redis connection during application startup"""
    return await get_redis_connection()


async def close_redis_connection() -> None:
    """Close Redis connection during application shutdown"""
    global _redis_connection
    if _redis_connection:
        await _redis_connection.close()
        _redis_connection = None

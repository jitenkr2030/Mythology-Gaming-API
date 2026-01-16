"""
Mythology Gaming API - PostgreSQL Connection Manager
Handles relational database connections for timeline events and dharma tracking
"""
import logging
from typing import Optional, List, AsyncGenerator
from contextlib import asynccontextmanager
from datetime import datetime
from uuid import uuid4

from sqlalchemy import create_engine, Column, String, Float, JSON, DateTime, Boolean, Text, Index
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.future import select
from sqlalchemy.exc import SQLAlchemyError

from config.settings import get_settings
from config.logging_config import LOGGER_DB

logger = logging.getLogger(LOGGER_DB)

# Base class for models
Base = declarative_base()


class GameSession(Base):
    """Tracks game sessions and their timeline state"""
    __tablename__ = "game_sessions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id = Column(String(100), nullable=False, index=True)
    current_timeline_id = Column(String(36), nullable=False)
    current_timeline_tick = Column(String(50), nullable=False, default="start")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    metadata = Column(JSON, nullable=True)


class DharmaLog(Base):
    """Records dharma evaluation for each player action"""
    __tablename__ = "dharma_logs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    session_id = Column(String(36), nullable=False, index=True)
    character_id = Column(String(100), nullable=False, index=True)
    action_type = Column(String(100), nullable=False)
    action_context = Column(JSON, nullable=True)
    
    # Axis scores (-1.0 to 1.0)
    satya_score = Column(Float, nullable=False, default=0.0)
    kartavya_score = Column(Float, nullable=False, default=0.0)
    karuna_score = Column(Float, nullable=False, default=0.0)
    ahimsa_score = Column(Float, nullable=False, default=0.0)
    nyaya_score = Column(Float, nullable=False, default=0.0)
    
    net_karma = Column(Float, nullable=False, default=0.0)
    is_divine_intervention = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)


class TimelineEvent(Base):
    """Tracks canonical events that have occurred in a game session"""
    __tablename__ = "timeline_events"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    session_id = Column(String(36), nullable=False, index=True)
    event_id = Column(String(100), nullable=False)  # Canonical event identifier
    event_name = Column(String(200), nullable=False)
    event_type = Column(String(50), nullable=False)  # birth, death, battle, revelation, etc.
    tick_number = Column(String(50), nullable=False)
    occurred_at = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSON, nullable=True)
    
    # Indexes for efficient querying
    __table_args__ = (
        Index('ix_timeline_session_tick', 'session_id', 'tick_number'),
    )


class TimelineDependency(Base):
    """Defines canonical dependencies between events"""
    __tablename__ = "timeline_dependencies"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    event_id = Column(String(100), nullable=False, index=True)
    prerequisite_event_id = Column(String(100), nullable=False)
    dependency_type = Column(String(50), default="required")  # required, optional, blocking


class CharacterState(Base):
    """Tracks character state within a game session"""
    __tablename__ = "character_states"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    session_id = Column(String(36), nullable=False, index=True)
    character_id = Column(String(100), nullable=False, index=True)
    
    is_alive = Column(Boolean, default=True)
    location = Column(String(100), nullable=True)
    current_karma = Column(Float, default=0.0)
    
    active_boons = Column(JSON, nullable=True)
    active_curses = Column(JSON, nullable=True)
    knowledge_state = Column(JSON, nullable=True)  # What character knows
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PostgresConnection:
    """
    Manages PostgreSQL database connections and provides ORM operations
    """
    
    def __init__(
        self, 
        dsn: str, 
        echo: bool = False
    ):
        self.dsn = dsn
        self.echo = echo
        self._sync_engine = None
        self._async_engine = None
        self._session_factory = None
        self._async_session_factory = None
    
    def _create_sync_engine(self):
        """Create synchronous SQLAlchemy engine"""
        if self._sync_engine is None:
            self._sync_engine = create_engine(
                self.dsn,
                echo=self.echo,
                pool_pre_ping=True,
                pool_size=5,
                max_overflow=10
            )
        return self._sync_engine
    
    def _create_async_engine(self):
        """Create asynchronous SQLAlchemy engine"""
        if self._async_engine is None:
            self._async_engine = create_async_engine(
                self.dsn.replace("postgresql+asyncpg", "postgresql+psycopg2"),
                echo=self.echo,
                pool_pre_ping=True,
                pool_size=5,
                max_overflow=10
            )
            self._async_session_factory = async_sessionmaker(
                self._async_engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
        return self._async_engine
    
    async def connect(self) -> None:
        """Initialize database connection and create tables"""
        logger.info(f"Connecting to PostgreSQL...")
        
        # Create all tables
        sync_engine = self._create_sync_engine()
        Base.metadata.create_all(sync_engine)
        
        logger.info("PostgreSQL connection established and tables created")
    
    async def close(self) -> None:
        """Close database connections"""
        if self._async_engine:
            await self._async_engine.dispose()
            logger.info("PostgreSQL connection closed")
    
    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get an async database session"""
        if self._async_session_factory is None:
            self._create_async_engine()
        
        session = self._async_session_factory()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
    
    # Game Session Methods
    
    async def create_session(
        self, 
        user_id: str, 
        timeline_id: str = "default",
        metadata: Optional[dict] = None
    ) -> GameSession:
        """Create a new game session"""
        async with self.get_session() as session:
            game_session = GameSession(
                user_id=user_id,
                current_timeline_id=timeline_id,
                current_timeline_tick="start",
                metadata=metadata
            )
            session.add(game_session)
            await session.flush()
            await session.refresh(game_session)
            logger.info(f"Created game session: {game_session.id}")
            return game_session
    
    async def get_session(self, session_id: str) -> Optional[GameSession]:
        """Get a game session by ID"""
        async with self.get_session() as session:
            result = await session.execute(
                select(GameSession).where(GameSession.id == session_id)
            )
            return result.scalar_one_or_none()
    
    async def update_session_tick(
        self, 
        session_id: str, 
        tick: str
    ) -> None:
        """Update the current timeline tick for a session"""
        async with self.get_session() as session:
            result = await session.execute(
                select(GameSession).where(GameSession.id == session_id)
            )
            game_session = result.scalar_one_or_none()
            if game_session:
                game_session.current_timeline_tick = tick
                logger.info(f"Updated session {session_id} to tick: {tick}")
    
    # Timeline Event Methods
    
    async def record_event(
        self, 
        session_id: str,
        event_id: str,
        event_name: str,
        event_type: str,
        tick: str,
        metadata: Optional[dict] = None
    ) -> TimelineEvent:
        """Record a canonical event occurrence"""
        async with self.get_session() as session:
            event = TimelineEvent(
                session_id=session_id,
                event_id=event_id,
                event_name=event_name,
                event_type=event_type,
                tick_number=tick,
                metadata=metadata
            )
            session.add(event)
            await session.flush()
            await session.refresh(event)
            logger.info(f"Recorded timeline event: {event_id} at tick {tick}")
            return event
    
    async def get_completed_events(
        self, 
        session_id: str
    ) -> List[str]:
        """Get list of event IDs that have occurred in a session"""
        async with self.get_session() as session:
            result = await session.execute(
                select(TimelineEvent.event_id).where(
                    TimelineEvent.session_id == session_id
                )
            )
            return [row[0] for row in result.fetchall()]
    
    async def check_event_prerequisites(
        self, 
        session_id: str,
        event_id: str
    ) -> Dict[str, Any]:
        """Check if all prerequisites for an event have been met"""
        async with self.get_session() as session:
            # Get dependencies for this event
            result = await session.execute(
                select(TimelineDependency).where(
                    TimelineDependency.event_id == event_id
                )
            )
            dependencies = result.fetchall()
            
            # Get completed events
            completed = await self.get_completed_events(session_id)
            
            missing = []
            for dep in dependencies:
                prereq_id = dep.prerequisite_event_id
                if prereq_id not in completed:
                    missing.append(prereq_id)
            
            return {
                "can_proceed": len(missing) == 0,
                "missing_prerequisites": missing
            }
    
    # Dharma Log Methods
    
    async def log_dharma_action(
        self,
        session_id: str,
        character_id: str,
        action_type: str,
        axis_scores: Dict[str, float],
        net_karma: float,
        action_context: Optional[dict] = None,
        is_divine_intervention: bool = False,
        notes: Optional[str] = None
    ) -> DharmaLog:
        """Log a dharma evaluation result"""
        async with self.get_session() as session:
            log = DharmaLog(
                session_id=session_id,
                character_id=character_id,
                action_type=action_type,
                action_context=action_context,
                satya_score=axis_scores.get("satya", 0.0),
                kartavya_score=axis_scores.get("kartavya", 0.0),
                karuna_score=axis_scores.get("karuna", 0.0),
                ahimsa_score=axis_scores.get("ahimsa", 0.0),
                nyaya_score=axis_scores.get("nyaya", 0.0),
                net_karma=net_karma,
                is_divine_intervention=is_divine_intervention,
                notes=notes
            )
            session.add(log)
            await session.flush()
            await session.refresh(log)
            logger.info(f"Logged dharma action: {action_type} (karma: {net_karma:.3f})")
            return log
    
    async def get_character_karma(self, session_id: str, character_id: str) -> float:
        """Get current karma for a character in a session"""
        async with self.get_session() as session:
            result = await session.execute(
                select(DharmaLog.net_karma).where(
                    DharmaLog.session_id == session_id,
                    DharmaLog.character_id == character_id
                ).order_by(DharmaLog.created_at.desc())
            )
            records = result.fetchall()
            if records:
                return sum(r[0] for r in records) / len(records)
            return 0.0


# Connection singleton
_postgres_connection: Optional[PostgresConnection] = None


def get_postgres_connection() -> PostgresConnection:
    """
    Get or create the PostgreSQL connection singleton
    """
    global _postgres_connection
    
    if _postgres_connection is None:
        settings = get_settings()
        _postgres_connection = PostgresConnection(
            dsn=settings.postgres.dsn,
            echo=settings.api.debug
        )
    
    return _postgres_connection


async def init_postgres_connection() -> PostgresConnection:
    """Initialize PostgreSQL connection during application startup"""
    conn = get_postgres_connection()
    await conn.connect()
    return conn


async def close_postgres_connection() -> None:
    """Close PostgreSQL connection during application shutdown"""
    global _postgres_connection
    if _postgres_connection:
        await _postgres_connection.close()
        _postgres_connection = None

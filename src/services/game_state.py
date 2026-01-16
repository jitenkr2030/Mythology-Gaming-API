"""
Mythology Gaming API - Game State Service
Orchestrates the three core engines for game state management
"""
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from config.settings import get_settings
from config.logging_config import LOGGER_DB
from engines import get_lore_engine, get_dharma_engine, get_timeline_engine
from database import get_postgres_connection

logger = logging.getLogger(LOGGER_DB)


@dataclass
class GameState:
    """Represents the current state of a game session"""
    session_id: str
    user_id: str
    timeline_id: str
    current_tick: str
    characters: Dict[str, Dict[str, Any]]
    completed_events: List[str]
    karma_scores: Dict[str, float]


class GameStateService:
    """
    Orchestrates the three core engines for game state management.
    
    Provides a unified interface for:
    - Character state management
    - Dharma tracking across sessions
    - Timeline progression
    """
    
    def __init__(self):
        self.lore_engine = get_lore_engine()
        self.dharma_engine = get_dharma_engine()
        self.timeline_engine = get_timeline_engine()
        self.postgres = get_postgres_connection()
        self.settings = get_settings()
        self._state_cache: Dict[str, GameState] = {}
    
    async def initialize_session(
        self,
        user_id: str,
        timeline_id: str = "default",
        initial_tick: str = "start",
        character_ids: Optional[List[str]] = None
    ) -> GameState:
        """
        Initialize a new game session
        
        Args:
            user_id: User identifier
            timeline_id: Timeline variant to use
            initial_tick: Starting timeline position
            character_ids: Optional list of character IDs to preload
        
        Returns:
            Initialized GameState
        """
        logger.info(f"Initializing session for user {user_id}")
        
        # Create session in database
        session = await self.postgres.create_session(
            user_id=user_id,
            timeline_id=timeline_id,
            metadata={"initial_tick": initial_tick}
        )
        
        # Preload characters if specified
        characters = {}
        if character_ids:
            for char_id in character_ids:
                character_data = await self.lore_engine.get_character(char_id)
                if character_data:
                    characters[char_id] = character_data
        
        # Create game state
        state = GameState(
            session_id=session.id,
            user_id=user_id,
            timeline_id=timeline_id,
            current_tick=initial_tick,
            characters=characters,
            completed_events=[],
            karma_scores={}
        )
        
        # Cache the state
        self._state_cache[session.id] = state
        
        logger.info(f"Session {session.id} initialized at tick '{initial_tick}'")
        return state
    
    async def get_session_state(self, session_id: str) -> Optional[GameState]:
        """
        Get the current state of a session
        
        Args:
            session_id: Session identifier
        
        Returns:
            GameState or None if not found
        """
        # Check cache first
        if session_id in self._state_cache:
            return self._state_cache[session_id]
        
        # Load from database
        session = await self.postgres.get_session(session_id)
        if not session:
            return None
        
        # Get completed events
        completed = await self.timeline_engine.get_completed_events(session_id)
        
        # Create state
        state = GameState(
            session_id=session_id,
            user_id=session.user_id,
            timeline_id=session.current_timeline_id,
            current_tick=session.current_timeline_tick,
            characters={},
            completed_events=completed,
            karma_scores={}
        )
        
        # Cache it
        self._state_cache[session_id] = state
        
        return state
    
    async def load_character(
        self,
        session_id: str,
        character_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Load a character into the session state
        
        Args:
            session_id: Session identifier
            character_id: Character identifier to load
        
        Returns:
            Character data or None if not found
        """
        state = await self.get_session_state(session_id)
        if not state:
            return None
        
        # Check if already loaded
        if character_id in state.characters:
            return state.characters[character_id]
        
        # Load character data
        character = await self.lore_engine.get_character(character_id)
        if character:
            state.characters[character_id] = character
            logger.debug(f"Loaded character {character_id} into session {session_id}")
        
        return character
    
    async def evaluate_and_record_action(
        self,
        session_id: str,
        character_id: str,
        action_type: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Evaluate a dharmic action and record the result
        
        Args:
            session_id: Session identifier
            character_id: Character performing the action
            action_type: Type of action
            context: Additional context for evaluation
        
        Returns:
            Dharma evaluation result
        """
        # Ensure character is loaded
        await self.load_character(session_id, character_id)
        
        # Get character role from loaded data
        state = await self.get_session_state(session_id)
        character = state.characters.get(character_id, {})
        
        # Build dharma context
        from engines.dharma_engine import DharmaContext
        dharma_context = DharmaContext(
            action_type=action_type,
            character_id=character_id,
            session_id=session_id,
            role=context.get("role", "warrior") if context else "warrior",
            in_war=context.get("in_war", False) if context else False,
            in_exile=context.get("in_exile", False) if context else False,
            under_vow=context.get("under_vow", False) if context else False,
            promise_made=context.get("promise_made", False) if context else False,
            target_relationship=context.get("target_relationship", "enemy") if context else "enemy",
            knows_full_truth=context.get("knows_truth", True) if context else True,
            acting_in_self_defense=context.get("self_defense", False) if context else False
        )
        
        # Evaluate dharma
        result = await self.dharma_engine.evaluate_action(dharma_context)
        
        # Log the action
        await self.dharma_engine.log_action(
            session_id=session_id,
            character_id=character_id,
            action_type=action_type,
            axis_scores={
                "satya": result["axes"]["satya"]["score"],
                "kartavya": result["axes"]["kartavya"]["score"],
                "karuna": result["axes"]["karuna"]["score"],
                "ahimsa": result["axes"]["ahimsa"]["score"],
                "nyaya": result["axes"]["nyaya"]["score"]
            },
            net_karma=result["net_karma"],
            context=context,
            is_divine_intervention=result["triggers_divine_intervention"]
        )
        
        # Update karma score
        if character_id not in state.karma_scores:
            state.karma_scores[character_id] = 0.0
        state.karma_scores[character_id] = result["net_karma"]
        
        logger.info(f"Action '{action_type}' by {character_id}: karma={result['net_karma']:.3f}")
        
        return result
    
    async def record_timeline_event(
        self,
        session_id: str,
        event_id: str,
        event_name: str,
        event_type: str,
        tick: str,
        participants: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Record a timeline event with validation
        
        Args:
            session_id: Session identifier
            event_id: Canonical event identifier
            event_name: Human-readable name
            event_type: Type of event
            tick: Timeline position
            participants: Event participants
        
        Returns:
            Validation result
        """
        from engines.timeline_engine import TimelineEvent
        
        # Update session tick if needed
        state = await self.get_session_state(session_id)
        if tick != state.current_tick:
            await self.timeline_engine.update_session_tick(session_id, tick)
            state.current_tick = tick
        
        # Create and record event
        event = TimelineEvent(
            event_id=event_id,
            name=event_name,
            event_type=event_type,
            tick=tick,
            participants=participants or []
        )
        
        result = await self.timeline_engine.record_event(session_id, event)
        
        # Update completed events
        if result.status in ["allowed", "divine_intervention"]:
            state.completed_events.append(event_id)
        
        logger.info(f"Timeline event '{event_id}' at {tick}: {result.status}")
        
        return {
            "status": result.status,
            "reason": result.reason,
            "missing_prerequisites": result.missing_prerequisites,
            "narrative_guidance": result.narrative_guidance
        }
    
    async def get_character_state(
        self,
        session_id: str,
        character_id: str
    ) -> Dict[str, Any]:
        """
        Get the complete state of a character in a session
        
        Args:
            session_id: Session identifier
            character_id: Character identifier
        
        Returns:
            Character state including lore, karma, and status
        """
        state = await self.get_session_state(session_id)
        if not state:
            return {"error": "Session not found"}
        
        # Get lore data
        lore = await self.lore_engine.get_character(character_id)
        
        # Get karma
        karma = state.karma_scores.get(character_id, 0.0)
        
        # Check if character is alive (based on completed events)
        death_event = f"death_{character_id}"
        is_alive = death_event not in state.completed_events
        
        return {
            "character": lore,
            "karma": karma,
            "is_alive": is_alive,
            "dharma_assessment": self._get_karma_assessment(karma),
            "relationships": lore.get("relationships", {}) if lore else {}
        }
    
    async def validate_action(
        self,
        session_id: str,
        character_id: str,
        action_type: str,
        target_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Quick validation of an action without full evaluation
        
        Args:
            session_id: Session identifier
            character_id: Character performing the action
            action_type: Type of action
            target_id: Optional target of the action
        
        Returns:
            Validation result with allowed status and any constraints
        """
        # Check lore constraints
        lore_result = await self.lore_engine.validate_character_action(
            character_id, action_type, target_id
        )
        
        if not lore_result["valid"]:
            return {
                "allowed": False,
                "reason": lore_result["reason"],
                "source": "lore"
            }
        
        # Get character constraints
        state = await self.get_session_state(session_id)
        character = state.characters.get(character_id)
        
        if character:
            constraints = character.get("constraints", {})
            
            # Check specific constraints
            if action_type == "attack_unarmed" and constraints.get("cannot_attack_unarmed"):
                return {
                    "allowed": False,
                    "reason": "Character cannot attack unarmed opponents",
                    "source": "lore"
                }
        
        return {
            "allowed": True,
            "reason": "Action permitted",
            "source": "lore"
        }
    
    def _get_karma_assessment(self, karma: float) -> str:
        """Get human-readable karma assessment"""
        if karma >= 0.5:
            return "Dharmic"
        elif karma >= 0.0:
            return "Neutral-Positive"
        elif karma >= -0.5:
            return "Neutral-Negative"
        else:
            return "Adharmic"
    
    async def export_session(self, session_id: str) -> Dict[str, Any]:
        """
        Export complete session state for save/load
        
        Args:
            session_id: Session identifier
        
        Returns:
            Complete session state dictionary
        """
        state = await self.get_session_state(session_id)
        if not state:
            return {"error": "Session not found"}
        
        return {
            "session_id": state.session_id,
            "user_id": state.user_id,
            "timeline_id": state.timeline_id,
            "current_tick": state.current_tick,
            "completed_events": state.completed_events,
            "karma_scores": state.karma_scores,
            "character_states": {
                char_id: {
                    "id": char_id,
                    "name": char_data.get("name", ""),
                    "is_alive": f"death_{char_id}" not in state.completed_events
                }
                for char_id, char_data in state.characters.items()
            }
        }
    
    async def import_session(self, session_data: Dict[str, Any]) -> str:
        """
        Import a session state from saved data
        
        Args:
            session_data: Session state dictionary
        
        Returns:
            New session ID
        """
        # Create new session
        session = await self.postgres.create_session(
            user_id=session_data["user_id"],
            timeline_id=session_data["timeline_id"],
            metadata={"imported": True}
        )
        
        # Update tick
        await self.postgres.update_session_tick(
            session.id,
            session_data["current_tick"]
        )
        
        # Record completed events
        for event_id in session_data.get("completed_events", []):
            # Would need to fetch event details from somewhere
            # For now, just record the ID
            pass
        
        # Restore karma scores
        # These would be stored in dharma logs
        state = GameState(
            session_id=session.id,
            user_id=session_data["user_id"],
            timeline_id=session_data["timeline_id"],
            current_tick=session_data["current_tick"],
            characters={},
            completed_events=session_data.get("completed_events", []),
            karma_scores=session_data.get("karma_scores", {})
        )
        
        self._state_cache[session.id] = state
        
        return session.id

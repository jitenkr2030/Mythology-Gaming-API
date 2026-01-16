"""
Mythology Gaming API - Timeline Consistency Validator
Ensures events occur in canonically valid order
"""
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, field

from config.settings import get_settings
from config.logging_config import LOGGER_TIMELINE
from database import get_postgres_connection, get_redis_connection

logger = logging.getLogger(LOGGER_TIMELINE)


@dataclass
class TimelineEvent:
    """Represents a canonical timeline event"""
    event_id: str
    name: str
    event_type: str
    tick: str
    
    # Dependencies
    prerequisites: List[str] = field(default_factory=list)
    blocking_events: List[str] = field(default_factory=list)
    
    # Participants
    participants: List[str] = field(default_factory=list)
    
    # Metadata
    description: Optional[str] = None
    is_divine: bool = False
    source_text: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of timeline validation"""
    status: str
    event_id: str
    reason: Optional[str] = None
    missing_prerequisites: List[str] = field(default_factory=list)
    override_type: Optional[str] = None
    narrative_guidance: Optional[str] = None


class TimelineEngine:
    """
    The Timeline Consistency Validator ensures that game events occur
    in canonically valid order and prevents mythological contradictions.
    """
    
    def __init__(self):
        self.postgres = None
        self.redis = None
        self.settings = get_settings()
    
    async def initialize(self) -> None:
        """Initialize the timeline engine connections"""
        self.postgres = await get_postgres_connection()
        self.redis = await get_redis_connection()
        logger.info("Timeline Engine initialized")
    
    async def validate_event(
        self,
        session_id: str,
        event: TimelineEvent
    ) -> ValidationResult:
        """
        Validate if an event can occur at this point in the timeline
        
        Args:
            session_id: Game session identifier
            event: The event to validate
        
        Returns:
            ValidationResult with status and any blocking issues
        """
        # Check cache for session state
        cache_key = f"timeline:{session_id}"
        state = await self.redis.get(cache_key)
        
        if not state:
            # Load from database
            completed = await self.postgres.get_completed_events(session_id)
            state = {"completed_events": completed}
        
        # Check prerequisites
        missing = []
        for prereq in event.prerequisites:
            if prereq not in state["completed_events"]:
                missing.append(prereq)
        
        if missing:
            return ValidationResult(
                status="blocked",
                event_id=event.event_id,
                reason="Missing prerequisite events",
                missing_prerequisites=missing
            )
        
        # Check blocking events
        for blocking in event.blocking_events:
            if blocking in state["completed_events"]:
                return ValidationResult(
                    status="blocked",
                    event_id=event.event_id,
                    reason=f"Blocked by completed event: {blocking}"
                )
        
        # Check for canonical death conflicts
        death_validation = await self._validate_death_event(event, state)
        if death_validation:
            return death_validation
        
        # Event is valid
        return ValidationResult(
            status="allowed",
            event_id=event.event_id,
            reason="All canonical checks passed"
        )
    
    async def record_event(
        self,
        session_id: str,
        event: TimelineEvent
    ) -> ValidationResult:
        """
        Validate and record an event in the timeline
        
        Args:
            session_id: Game session identifier
            event: The event to record
        
        Returns:
            ValidationResult with final status
        """
        # Validate first
        validation = await self.validate_event(session_id, event)
        
        if validation.status == "blocked":
            return validation
        
        # Record in database
        await self.postgres.record_event(
            session_id=session_id,
            event_id=event.event_id,
            event_name=event.name,
            event_type=event.event_type,
            tick=event.tick,
            metadata={
                "participants": event.participants,
                "description": event.description,
                "is_divine": event.is_divine
            }
        )
        
        # Update cache
        cache_key = f"timeline:{session_id}"
        state = await self.redis.get(cache_key) or {"completed_events": []}
        state["completed_events"].append(event.event_id)
        await self.redis.set(cache_key, state)
        
        logger.info(f"Recorded timeline event: {event.event_id} in session {session_id}")
        
        # Add divine intervention guidance if needed
        if event.is_divine:
            validation.status = "divine_intervention"
            validation.override_type = "divine_event"
            validation.narrative_guidance = "A divine event has occurred. Consider appropriate celestial manifestations."
        
        return validation
    
    async def _validate_death_event(
        self,
        event: TimelineEvent,
        state: Dict[str, Any]
    ) -> Optional[ValidationResult]:
        """Validate that death events are canonically appropriate"""
        if event.event_type != "death":
            return None
        
        # Check for character-specific death rules
        death_rules = {
            "karna": {
                "must_die_in": ["mahabharata_war_day17", "mahabharata_war_day18"],
                "cannot_die_before": ["arjuna_gains_divine_weapon"],
                "must_be_killed_by": ["arjuna"],
                "cannot_kill_unarmed": True
            },
            "bhishma": {
                "must_die_in": ["bhishma_shiva", "winter_solstice"],
                "cannot_die_before": ["bhishma_chooses_death_time"],
                "can_choose_death": True
            },
            "duryodhana": {
                "must_die_in": ["mahabharata_war_day18"],
                "cannot_die_before": ["mahabharata_war_day17"]
            },
            "abhimanyu": {
                "must_die_in": ["chakravyuh_battle"],
                "cannot_die_unless": ["chakravyuh_formed"]
            }
        }
        
        character = None
        for participant in event.participants:
            if participant in death_rules:
                character = participant
                break
        
        if not character:
            return None
        
        rules = death_rules[character]
        
        # Check if character can die at all
        if rules.get("can_choose_death"):
            return None
        
        # Check required death event
        if "must_die_in" in rules:
            allowed = False
            for allowed_event in rules["must_die_in"]:
                if allowed_event in state["completed_events"]:
                    allowed = True
                    break
            
            if not allowed:
                return ValidationResult(
                    status="blocked",
                    event_id=event.event_id,
                    reason=f"{character} cannot die yet - must reach canonical death event"
                )
        
        # Check required prior events
        if "cannot_die_before" in rules:
            for blocker in rules["cannot_die_before"]:
                if blocker not in state["completed_events"]:
                    return ValidationResult(
                        status="blocked",
                        event_id=event.event_id,
                        reason=f"{character} cannot die before {blocker}"
                    )
        
        return None
    
    async def _validate_knowledge(
        self,
        event: TimelineEvent,
        state: Dict[str, Any]
    ) -> Optional[ValidationResult]:
        """Validate that knowledge revelations are appropriate"""
        return None
    
    async def get_completed_events(
        self, 
        session_id: str
    ) -> List[str]:
        """Get list of completed event IDs for a session"""
        return await self.postgres.get_completed_events(session_id)
    
    async def get_session_tick(
        self, 
        session_id: str
    ) -> str:
        """Get the current timeline tick for a session"""
        session = await self.postgres.get_session(session_id)
        if session:
            return session.current_timeline_tick
        return "unknown"
    
    async def update_session_tick(
        self,
        session_id: str,
        tick: str
    ) -> None:
        """Update the current timeline tick"""
        await self.postgres.update_session_tick(session_id, tick)
        
        # Invalidate cache
        await self.redis.delete(f"timeline:{session_id}")
    
    async def check_canonical_rule(
        self,
        session_id: str,
        rule_name: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check a specific canonical rule"""
        rules = {
            "karna_birth_knowledge": {
                "valid": True,
                "message": "Kunti can reveal Karna's birth secret"
            },
            "abhimanyu_chakravyuh": {
                "valid": True,
                "message": "Abhimanyu knows Chakravyuh entry (from womb learning)"
            },
            "bhishma_death_timing": {
                "valid": context.get("can_choose", False),
                "message": "Bhishma can choose his death time"
            }
        }
        
        if rule_name not in rules:
            return {
                "valid": False,
                "reason": f"Unknown rule: {rule_name}",
                "available_rules": list(rules.keys())
            }
        
        rule = rules[rule_name]
        return {
            "valid": rule["valid"],
            "rule": rule_name,
            "message": rule["message"]
        }


# Engine singleton
_timeline_engine: Optional[TimelineEngine] = None


def get_timeline_engine() -> TimelineEngine:
    """Get or create the Timeline Engine singleton"""
    global _timeline_engine
    if _timeline_engine is None:
        _timeline_engine = TimelineEngine()
    return _timeline_engine

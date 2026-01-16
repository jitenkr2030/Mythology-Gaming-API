"""
Mythology Gaming API - REST API Routes
Exposes the three core engines via REST endpoints
"""
import logging
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse

from models import (
    CharacterResponse,
    DharmaEvaluationRequest,
    DharmaEvaluationResponse,
    TimelineValidationRequest,
    TimelineValidationResponse,
    WeaponCompatibilityRequest,
    WeaponCompatibilityResponse,
    CreateSessionRequest,
    CreateSessionResponse,
    LogDharmaActionRequest
)
from engines import get_lore_engine, get_dharma_engine, get_timeline_engine
from database import get_postgres_connection

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", tags=["Health"])
async def health_check():
    """Check API health and component status"""
    lore = get_lore_engine()
    dharma = get_dharma_engine()
    timeline = get_timeline_engine()
    
    components = {
        "lore_engine": "initialized" if lore.neo4j else "not initialized",
        "dharma_engine": "initialized" if dharma.postgres else "not initialized",
        "timeline_engine": "initialized" if timeline.postgres else "not initialized"
    }
    
    all_ready = all(v == "initialized" for v in components.values())
    
    return {
        "status": "healthy" if all_ready else "degraded",
        "version": "1.0.0",
        "components": components
    }


# Character Lore Endpoints

@router.get("/lore/character/{character_id}", response_model=CharacterResponse, tags=["Lore"])
async def get_character(character_id: str):
    """Get complete character lore"""
    lore = get_lore_engine()
    
    try:
        character = await lore.get_character(character_id)
        
        if not character:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Character '{character_id}' not found"
            )
        
        return CharacterResponse(**character)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching character: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve character data"
        )


@router.get("/lore/character/{character_id}/relationships", tags=["Lore"])
async def get_character_relationships(
    character_id: str,
    relationship_type: Optional[str] = None
):
    """Get relationships for a character"""
    lore = get_lore_engine()
    
    try:
        relationships = await lore.get_relationships(character_id, relationship_type)
        return {"character_id": character_id, "relationships": relationships}
    
    except Exception as e:
        logger.error(f"Error fetching relationships: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve relationships"
        )


@router.get("/lore/character/{character_id}/lineage", tags=["Lore"])
async def get_character_lineage(character_id: str):
    """Get ancestors and descendants of a character"""
    lore = get_lore_engine()
    
    try:
        lineage = await lore.get_lineage(character_id)
        return {"character_id": character_id, "lineage": lineage}
    
    except Exception as e:
        logger.error(f"Error fetching lineage: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve lineage data"
        )


@router.post("/lore/weapon/compatibility", response_model=WeaponCompatibilityResponse, tags=["Lore"])
async def check_weapon_compatibility(request: WeaponCompatibilityRequest):
    """Check if a character can wield a specific weapon"""
    lore = get_lore_engine()
    
    try:
        result = await lore.check_weapon_compatibility(
            request.character_id,
            request.weapon_id
        )
        
        return WeaponCompatibilityResponse(
            valid=result.get("valid", False),
            character_id=request.character_id,
            weapon_id=request.weapon_id,
            can_wield=result.get("can_wield", False),
            restricted=result.get("restricted", False),
            reason=result.get("reason"),
            prerequisite=result.get("prerequisite")
        )
    
    except Exception as e:
        logger.error(f"Error checking weapon compatibility: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check weapon compatibility"
        )


# Dharma Decision Tree Endpoints

@router.post("/dharma/evaluate", response_model=DharmaEvaluationResponse, tags=["Dharma"])
async def evaluate_dharma(request: DharmaEvaluationRequest):
    """Evaluate a player action against dharmic principles"""
    dharma = get_dharma_engine()
    
    try:
        from engines.dharma_engine import DharmaContext
        
        context = DharmaContext(
            action_type=request.action_type,
            character_id=request.character_id,
            session_id=request.session_id,
            role=request.actor_role,
            age=request.actor_age,
            in_war=request.in_war,
            in_exile=request.in_exile,
            under_vow=request.under_vow,
            promise_made=request.promise_made,
            target_relationship=request.target_relationship,
            knows_full_truth=request.actor_knows_truth,
            acting_in_self_defense=request.is_self_defense
        )
        
        result = await dharma.evaluate_action(context)
        
        from models.schemas import AxisScoreResponse
        
        return DharmaEvaluationResponse(
            valid=result["valid"],
            character_id=request.character_id,
            action_type=request.action_type,
            satya=AxisScoreResponse(
                axis="satya",
                score=result["axes"]["satya"]["score"],
                assessment=result["axes"]["satya"]["assessment"]
            ),
            kartavya=AxisScoreResponse(
                axis="kartavya",
                score=result["axes"]["kartavya"]["score"],
                assessment=result["axes"]["kartavya"]["assessment"]
            ),
            karuna=AxisScoreResponse(
                axis="karuna",
                score=result["axes"]["karuna"]["score"],
                assessment=result["axes"]["karuna"]["assessment"]
            ),
            ahimsa=AxisScoreResponse(
                axis="ahimsa",
                score=result["axes"]["ahimsa"]["score"],
                assessment=result["axes"]["ahimsa"]["assessment"]
            ),
            nyaya=AxisScoreResponse(
                axis="nyaya",
                score=result["axes"]["nyaya"]["score"],
                assessment=result["axes"]["nyaya"]["assessment"]
            ),
            net_karma=result["net_karma"],
            assessment=result["assessment"],
            triggers_divine_intervention=result["triggers_divine_intervention"],
            divine_intervention_type=result.get("divine_intervention_type"),
            future_consequences=result.get("future_consequences", []),
            recommended_narrative=result.get("recommended_narrative", ""),
            lore_references=result.get("lore_references", [])
        )
    
    except Exception as e:
        logger.error(f"Error evaluating dharma: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to evaluate dharmic decision"
        )


@router.post("/dharma/log", tags=["Dharma"])
async def log_dharma_action(request: LogDharmaActionRequest):
    """Log a dharma action result to the database"""
    dharma = get_dharma_engine()
    
    try:
        await dharma.log_action(
            session_id=request.session_id,
            character_id=request.character_id,
            action_type=request.action_type,
            axis_scores=request.axis_scores,
            net_karma=request.net_karma,
            context=request.context,
            is_divine_intervention=request.is_divine_intervention,
            notes=request.notes
        )
        
        return {"status": "logged", "character_id": request.character_id, "karma": request.net_karma}
    
    except Exception as e:
        logger.error(f"Error logging dharma action: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to log dharma action"
        )


@router.get("/dharma/karma/{session_id}/{character_id}", tags=["Dharma"])
async def get_character_karma(session_id: str, character_id: str):
    """Get current karma for a character in a session"""
    dharma = get_dharma_engine()
    
    try:
        karma = await dharma.get_character_karma(session_id, character_id)
        return {"session_id": session_id, "character_id": character_id, "karma": karma}
    
    except Exception as e:
        logger.error(f"Error getting karma: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve karma"
        )


# Timeline Consistency Endpoints

@router.post("/timeline/validate", response_model=TimelineValidationResponse, tags=["Timeline"])
async def validate_timeline_event(request: TimelineValidationRequest):
    """Validate if a timeline event can occur at this point"""
    timeline = get_timeline_engine()
    
    try:
        from engines.timeline_engine import TimelineEvent
        
        event = TimelineEvent(
            event_id=request.event_id,
            name=request.event_name,
            event_type=request.event_type,
            tick=request.tick,
            participants=request.participants
        )
        
        result = await timeline.validate_event(request.session_id, event)
        
        return TimelineValidationResponse(
            status=result.status,
            event_id=request.event_id,
            reason=result.reason,
            missing_prerequisites=result.missing_prerequisites,
            override_type=result.override_type
        )
    
    except Exception as e:
        logger.error(f"Error validating timeline: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to validate timeline event"
        )


@router.post("/timeline/event", response_model=TimelineValidationResponse, tags=["Timeline"])
async def record_timeline_event(request: TimelineValidationRequest):
    """Validate and record a timeline event"""
    timeline = get_timeline_engine()
    
    try:
        from engines.timeline_engine import TimelineEvent
        
        event = TimelineEvent(
            event_id=request.event_id,
            name=request.event_name,
            event_type=request.event_type,
            tick=request.tick,
            participants=request.participants
        )
        
        result = await timeline.record_event(request.session_id, event)
        
        return TimelineValidationResponse(
            status=result.status,
            event_id=request.event_id,
            reason=result.reason,
            missing_prerequisites=result.missing_prerequisites,
            override_type=result.override_type,
            narrative_guidance=result.narrative_guidance
        )
    
    except Exception as e:
        logger.error(f"Error recording timeline event: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to record timeline event"
        )


@router.get("/timeline/events/{session_id}", tags=["Timeline"])
async def get_completed_events(session_id: str):
    """Get list of completed events for a session"""
    timeline = get_timeline_engine()
    
    try:
        events = await timeline.get_completed_events(session_id)
        return {"session_id": session_id, "completed_events": events}
    
    except Exception as e:
        logger.error(f"Error fetching events: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve completed events"
        )


@router.get("/timeline/tick/{session_id}", tags=["Timeline"])
async def get_session_tick(session_id: str):
    """Get the current timeline tick for a session"""
    timeline = get_timeline_engine()
    
    try:
        tick = await timeline.get_session_tick(session_id)
        return {"session_id": session_id, "current_tick": tick}
    
    except Exception as e:
        logger.error(f"Error fetching tick: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve session tick"
        )


@router.put("/timeline/tick/{session_id}/{tick}", tags=["Timeline"])
async def update_session_tick(session_id: str, tick: str):
    """Update the current timeline tick for a session"""
    timeline = get_timeline_engine()
    
    try:
        await timeline.update_session_tick(session_id, tick)
        return {"status": "updated", "session_id": session_id, "new_tick": tick}
    
    except Exception as e:
        logger.error(f"Error updating tick: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update session tick"
        )


# Session Management Endpoints

@router.post("/session", response_model=CreateSessionResponse, tags=["Session"])
async def create_session(request: CreateSessionRequest):
    """Create a new game session"""
    postgres = get_postgres_connection()
    
    try:
        session = await postgres.create_session(
            user_id=request.user_id,
            timeline_id=request.timeline_id,
            metadata=request.metadata
        )
        
        return CreateSessionResponse(
            session_id=session.id,
            user_id=session.user_id,
            timeline_id=session.current_timeline_id,
            current_timeline_tick=session.current_timeline_tick,
            created_at=session.created_at
        )
    
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create session"
        )


# Mythology Data Endpoints

@router.get("/mythology/mahabharata/family", tags=["Mythology"])
async def get_mahabharata_family():
    """Get the core Mahabharata family tree"""
    lore = get_lore_engine()
    
    try:
        family = await lore.get_mahabharata_family()
        return family
    
    except Exception as e:
        logger.error(f"Error fetching Mahabharata family: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve family data"
        )


@router.get("/mythology/ramayana/family", tags=["Mythology"])
async def get_ramayana_family():
    """Get the core Ramayana family tree"""
    lore = get_lore_engine()
    
    try:
        family = await lore.get_ramayana_family()
        return family
    
    except Exception as e:
        logger.error(f"Error fetching Ramayana family: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve family data"
        )

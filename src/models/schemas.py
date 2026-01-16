"""
Mythology Gaming API - Pydantic Schemas
API request and response models
"""
from datetime import datetime
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, Field, field_validator


# Character Schemas

class CharacterRelationshipResponse(BaseModel):
    """Response for a single relationship"""
    type: str
    target_id: str
    target_name: str
    properties: Dict[str, Any] = Field(default_factory=dict)


class CharacterResponse(BaseModel):
    """Response for character lore query"""
    id: str
    name: str
    known_as: List[str] = Field(default_factory=list)
    
    # Lineage
    parents: List[Dict[str, str]] = Field(default_factory=list)
    children: List[Dict[str, str]] = Field(default_factory=list)
    
    # Traits
    traits: Dict[str, float] = Field(default_factory=dict)
    
    # Supernatural
    boons: List[Dict[str, Any]] = Field(default_factory=list)
    curses: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Constraints
    constraints: Dict[str, Any] = Field(default_factory=dict)
    can_wield: List[str] = Field(default_factory=list)
    cannot_wield: List[str] = Field(default_factory=list)
    
    # Relationships
    relationships: Dict[str, List[CharacterRelationshipResponse]] = Field(default_factory=dict)
    
    # Metadata
    species: Optional[str] = None
    origin_text: Optional[str] = None


# Dharma Schemas

class DharmaEvaluationRequest(BaseModel):
    """Request to evaluate a dharmic decision"""
    session_id: str
    character_id: str
    action_type: str
    
    # Context
    context: Dict[str, Any] = Field(default_factory=dict)
    target_id: Optional[str] = None
    target_relationship: str = "enemy"
    
    # Role modifiers
    actor_role: str = "warrior"
    actor_age: str = "adult"
    
    # Situational modifiers
    in_war: bool = False
    in_exile: bool = False
    under_vow: bool = False
    promise_made: bool = False
    
    # Knowledge
    actor_knows_truth: bool = True
    is_self_defense: bool = False


class AxisScoreResponse(BaseModel):
    """Response for a single axis score"""
    axis: str
    score: float
    weight: float = 1.0
    assessment: str  # "Upholds", "Violates", "Neutral", "Context-Dependent"


class DharmaEvaluationResponse(BaseModel):
    """Response for dharma evaluation"""
    valid: bool
    character_id: str
    action_type: str
    
    # Axis scores
    satya: AxisScoreResponse
    kartavya: AxisScoreResponse
    karuna: AxisScoreResponse
    ahimsa: AxisScoreResponse
    nyaya: AxisScoreResponse
    
    # Overall
    net_karma: float
    assessment: str  # "Dharmic", "Adharmic", "Context-Dependent"
    
    # Consequences
    triggers_divine_intervention: bool = False
    divine_intervention_type: Optional[str] = None
    future_consequences: List[str] = Field(default_factory=list)
    
    # Narrative
    recommended_narrative: str = ""
    lore_references: List[str] = Field(default_factory=list)


class LogDharmaActionRequest(BaseModel):
    """Request to log a dharma action result"""
    session_id: str
    character_id: str
    action_type: str
    axis_scores: Dict[str, float]
    net_karma: float
    context: Optional[Dict[str, Any]] = None
    is_divine_intervention: bool = False
    notes: Optional[str] = None


# Timeline Schemas

class TimelineValidationRequest(BaseModel):
    """Request to validate a timeline event"""
    session_id: str
    event_id: str
    event_name: str
    event_type: str
    tick: str
    participants: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TimelineValidationResponse(BaseModel):
    """Response for timeline validation"""
    status: str  # "allowed", "blocked", "soft_block", "divine_intervention"
    event_id: str
    reason: Optional[str] = None
    missing_prerequisites: List[str] = Field(default_factory=list)
    override_type: Optional[str] = None  # For divine intervention scenarios


class TimelineEventResponse(BaseModel):
    """Response for a timeline event"""
    event_id: str
    event_name: str
    event_type: str
    tick: str
    occurred_at: datetime
    participants: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Weapon Schemas

class WeaponCompatibilityRequest(BaseModel):
    """Request to check weapon compatibility"""
    character_id: str
    weapon_id: str


class WeaponCompatibilityResponse(BaseModel):
    """Response for weapon compatibility check"""
    valid: bool
    character_id: str
    weapon_id: str
    can_wield: bool
    restricted: bool = False
    reason: Optional[str] = None
    prerequisite: Optional[Dict[str, str]] = None


# Session Schemas

class CreateSessionRequest(BaseModel):
    """Request to create a new game session"""
    user_id: str
    timeline_id: str = "default"
    metadata: Optional[Dict[str, Any]] = None


class CreateSessionResponse(BaseModel):
    """Response for session creation"""
    session_id: str
    user_id: str
    timeline_id: str
    current_tick: str
    created_at: datetime


# Error Schemas

class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: Optional[str] = None
    code: str


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    components: Dict[str, str]

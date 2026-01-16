"""
Mythology Gaming API - Domain Models
Core domain entities for the mythology gaming system
"""
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class DharmaAxis(Enum):
    """The five core axes of dharmic evaluation"""
    SATYA = "satya"        # Truth
    KARTAVYA = "kartavya"  # Duty
    KARUNA = "karuna"      # Compassion
    AHIMSA = "ahimsa"      # Non-violence
    NYAYA = "nyaya"        # Justice


class RelationshipType(Enum):
    """Types of character relationships"""
    CHILD_OF = "CHILD_OF"
    PARENT_OF = "PARENT_OF"
    SPOUSE_OF = "SPOUSE_OF"
    GURU_OF = "GURU_OF"
    SHISHYA_OF = "SHISHYA_OF"
    ALLY_OF = "ALLY_OF"
    ENEMY_OF = "ENEMY_OF"
    LOYAL_TO = "LOYAL_TO"
    CURSED_BY = "CURSED_BY"
    GRANTED_BOOON = "GRANTED_BOOON"
    RESTRICTED_FROM = "RESTRICTED_FROM"
    CAN_WIELD = "CAN_WIELD"
    OWES_ALLEGIANCE = "OWES_ALLEGIANCE"


class EventType(Enum):
    """Types of timeline events"""
    BIRTH = "birth"
    DEATH = "death"
    BATTLE = "battle"
    REVELATION = "revelation"
    VOW = "vow"
    CURSE = "curse"
    BOON = "boon"
    MARRIAGE = "marriage"
    EXILE = "exile"
    CORONATION = "coronation"
    DIVINE_INTERVENTION = "divine_intervention"


@dataclass
class Character:
    """Domain model for a mythology character"""
    id: str
    name: str
    known_as: List[str] = field(default_factory=list)
    
    # Lineage
    parents: List[str] = field(default_factory=list)
    children: List[str] = field(default_factory=list)
    
    # Supernatural
    boons: List[Dict[str, Any]] = field(default_factory=list)
    curses: List[Dict[str, Any]] = field(default_factory=list)
    
    # Psychological traits (0.0 to 1.0 scale)
    traits: Dict[str, float] = field(default_factory=dict)
    
    # Lore constraints
    constraints: Dict[str, Any] = field(default_factory=dict)
    
    # Relationships
    relationships: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)
    
    # Metadata
    species: Optional[str] = None
    origin_text: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CharacterRelationship:
    """Represents a relationship between two characters"""
    from_character: str
    to_character: str
    relationship_type: RelationshipType
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GameAction:
    """Represents an action taken by a player or character in the game"""
    action_type: str  # e.g., "attack", "speak_truth", "show_mercy"
    actor_id: str     # Character performing the action
    target_id: Optional[str] = None  # Target of the action
    
    # Context
    context: Dict[str, Any] = field(default_factory=dict)
    location: Optional[str] = None
    timestamp: Optional[datetime] = None
    
    # Game state
    session_id: str = ""
    is_combat: bool = False
    is_divine_context: bool = False


@dataclass
class DharmaContext:
    """Context for evaluating a dharmic decision"""
    action: GameAction
    
    # Role-based considerations
    actor_role: str = "warrior"  # warrior, sage, king, householder, etc.
    actor_age: str = "adult"     # child, adult, elder
    
    # Situational modifiers
    in_war: bool = False
    in_exile: bool = False
    under_vow: bool = False
    promise_made: bool = False
    
    # Relationship context
    target_relationship: str = "enemy"  # enemy, ally, stranger, family
    
    # Knowledge state
    actor_knows_truth: bool = True
    is_self_defense: bool = False


@dataclass
class AxisScore:
    """Score for a single dharma axis"""
    axis: DharmaAxis
    score: float  # -1.0 (violates) to 1.0 (upholds)
    weight: float = 1.0
    reasoning: str = ""


@dataclass
class KarmaImpact:
    """Represents the karma impact of an action"""
    action_type: str
    axis_scores: List[AxisScore]
    net_karma: float
    
    # Flags for consequences
    triggers_divine_intervention: bool = False
    divine_intervention_type: Optional[str] = None
    future_consequences: List[str] = field(default_factory=list)
    moral_burden_increases: bool = False
    
    # Narrative guidance
    recommended_narrative: str = ""
    lore_references: List[str] = field(default_factory=list)


@dataclass
class DharmaResult:
    """Complete result of dharma evaluation"""
    valid: bool
    context: DharmaContext
    
    # Axis evaluations
    satya_score: float
    kartavya_score: float
    karuna_score: float
    ahimsa_score: float
    nyaya_score: float
    
    # Overall assessment
    net_karma: float
    assessment: str  # e.g., "Dharmic", "Adharmic", "Context-Dependent"
    
    # Consequences
    karma_impact: KarmaImpact
    
    # Divine intervention check
    divine_intervention: Optional[Dict[str, Any]] = None


@dataclass
class TimelineEvent:
    """A canonical event in the mythology timeline"""
    event_id: str
    name: str
    event_type: EventType
    tick: str  # Timeline position (e.g., "Year 1", "Day 10")
    
    # Dependencies
    prerequisites: List[str] = field(default_factory=list)
    blocking_events: List[str] = field(default_factory=list)
    
    # Event data
    description: Optional[str] = None
    participants: List[str] = field(default_factory=list)
    outcomes: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    source_text: Optional[str] = None
    is_divine_event: bool = False


@dataclass
class TimelineState:
    """Current state of a game session's timeline"""
    session_id: str
    current_tick: str
    completed_events: List[str] = field(default_factory=list)
    
    # Character states
    character_status: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    # Knowledge tracking
    revealed_truths: List[str] = field(default_factory=list)


@dataclass
class DivineIntervention:
    """Represents divine intervention in the game"""
    intervention_type: str  # e.g., "omens", "miracle", "curse_fulfillment"
    deity: Optional[str] = None
    trigger: str  # What action triggered this
    effect: Dict[str, Any] = field(default_factory=dict)
    narrative_guidance: str = ""

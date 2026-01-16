"""
Mythology Gaming API - Utility Functions
"""
import re
from typing import Optional


# Valid action types for dharma evaluation
VALID_ACTION_TYPES = {
    "attack",
    "attack_unarmed",
    "attack_woman",
    "attack_elder",
    "attack_guru",
    "kill",
    "speak_truth",
    "lie",
    "half_truth",
    "deceive",
    "show_mercy",
    "show_cruelty",
    "spare_life",
    "execute",
    "keep_promise",
    "break_promise",
    "perform_duty",
    "neglect_duty",
    "punish_guilty",
    "punish_innocent",
    "protect_weak",
    "ignore_injustice",
    "steal",
    "protect_property",
    "perform_ritual"
}


# Valid timeline tick patterns
TIMELINE_TICK_PATTERN = re.compile(
    r"^(Year|Solstice|Month|Day|Phase)\s+\d+(\s+-\s+.+)?$|^start$|^end$",
    re.IGNORECASE
)


# Event types
VALID_EVENT_TYPES = {
    "birth",
    "death",
    "battle",
    "revelation",
    "vow",
    "curse",
    "boon",
    "marriage",
    "exile",
    "coronation",
    "divine_intervention"
}


# Character roles for dharma evaluation
VALID_ROLES = {
    "warrior",
    "sage",
    "king",
    "householder",
    "sannyasin",
    "child",
    "elder",
    "student"
}


# Relationship types
VALID_RELATIONSHIPS = {
    "enemy",
    "ally",
    "stranger",
    "family",
    "guru",
    "student",
    "spouse",
    "rival"
}


def validate_action_type(action_type: str) -> tuple[bool, Optional[str]]:
    """
    Validate an action type for dharma evaluation
    
    Args:
        action_type: The action type to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not action_type or not action_type.strip():
        return False, "Action type cannot be empty"
    
    normalized = action_type.lower().strip().replace(" ", "_")
    
    if normalized not in VALID_ACTION_TYPES:
        return False, f"Unknown action type: {action_type}. Valid types: {', '.join(sorted(VALID_ACTION_TYPES))}"
    
    return True, None


def validate_timeline_tick(tick: str) -> tuple[bool, Optional[str]]:
    """
    Validate a timeline tick format
    
    Args:
        tick: The timeline tick string to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not tick or not tick.strip():
        return False, "Timeline tick cannot be empty"
    
    if not TIMELINE_TICK_PATTERN.match(tick):
        return False, f"Invalid timeline tick format: {tick}. Examples: 'Year 1', 'Day 10', 'Phase 3'"
    
    return True, None


def validate_event_type(event_type: str) -> tuple[bool, Optional[str]]:
    """
    Validate an event type
    
    Args:
        event_type: The event type to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not event_type or not event_type.strip():
        return False, "Event type cannot be empty"
    
    normalized = event_type.lower().strip()
    
    if normalized not in VALID_EVENT_TYPES:
        return False, f"Unknown event type: {event_type}. Valid types: {', '.join(sorted(VALID_EVENT_TYPES))}"
    
    return True, None


def validate_role(role: str) -> tuple[bool, Optional[str]]:
    """
    Validate a character role
    
    Args:
        role: The role to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not role or not role.strip():
        return True, None  # Role is optional
    
    normalized = role.lower().strip()
    
    if normalized not in VALID_ROLES:
        return False, f"Unknown role: {role}. Valid roles: {', '.join(sorted(VALID_ROLES))}"
    
    return True, None


def validate_relationship(relationship: str) -> tuple[bool, Optional[str]]:
    """
    Validate a target relationship type
    
    Args:
        relationship: The relationship type to validate
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not relationship or not relationship.strip():
        return True, None  # Relationship is optional
    
    normalized = relationship.lower().strip()
    
    if normalized not in VALID_RELATIONSHIPS:
        return False, f"Unknown relationship: {relationship}. Valid relationships: {', '.join(sorted(VALID_RELATIONSHIPS))}"
    
    return True, None


def normalize_action_type(action_type: str) -> str:
    """
    Normalize an action type string
    
    Args:
        action_type: The action type to normalize
    
    Returns:
        Normalized action type
    """
    return action_type.lower().strip().replace(" ", "_")


def calculate_axis_weight(
    role: str,
    axis: str,
    base_weight: float = 1.0
) -> float:
    """
    Calculate the weight for a dharma axis based on character role
    
    Args:
        role: Character role
        axis: Dharma axis name
        base_weight: Base weight multiplier
    
    Returns:
        Adjusted weight
    """
    role_modifiers = {
        "sage": {"ahimsa": 1.5, "satya": 1.3},
        "king": {"nyaya": 1.5, "kartavya": 1.3},
        "warrior": {"kartavya": 1.5, "ahimsa": 0.8},
        "householder": {"kartavya": 1.3, "karuna": 1.2},
        "sannyasin": {"ahimsa": 2.0, "satya": 1.5}
    }
    
    normalized_role = role.lower() if role else ""
    
    if normalized_role in role_modifiers:
        modifier = role_modifiers[normalized_role].get(axis, 1.0)
        return base_weight * modifier
    
    return base_weight


def format_karma(karma: float) -> str:
    """
    Format a karma value for display
    
    Args:
        karma: The karma value (-1.0 to 1.0)
    
    Returns:
        Formatted string representation
    """
    if karma >= 0.7:
        return "Highly Dharmic"
    elif karma >= 0.3:
        return "Dharmic"
    elif karma >= -0.3:
        return "Neutral"
    elif karma >= -0.7:
        return "Adharmic"
    else:
        return "Highly Adharmic"


def parse_mahabharata_tick(tick: str) -> dict:
    """
    Parse a Mahabharata timeline tick into components
    
    Args:
        tick: Timeline tick string (e.g., "Year -50", "Day 10")
    
    Returns:
        Dictionary with parsed components
    """
    result = {"original": tick, "era": None, "value": None, "phase": None}
    
    # Extract year
    year_match = re.search(r"Year\s+(-?\d+)", tick, re.IGNORECASE)
    if year_match:
        result["era"] = "Year"
        result["value"] = int(year_match.group(1))
        result["phase"] = "pre_war" if result["value"] < 0 else "war" if result["value"] == 0 else "post_war"
        return result
    
    # Extract day
    day_match = re.search(r"Day\s+(\d+)", tick, re.IGNORECASE)
    if day_match:
        result["era"] = "Day"
        result["value"] = int(day_match.group(1))
        return result
    
    # Extract phase
    phase_match = re.search(r"Phase\s+(\d+)", tick, re.IGNORECASE)
    if phase_match:
        result["era"] = "Phase"
        result["value"] = int(phase_match.group(1))
        return result
    
    # Check for special values
    if tick.lower() == "start":
        result["era"] = "Special"
        result["value"] = -float("inf")
    elif tick.lower() == "end":
        result["era"] = "Special"
        result["value"] = float("inf")
    
    return result

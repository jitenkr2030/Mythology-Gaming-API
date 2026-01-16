"""
Mythology Gaming API - Character Lore Engine
Manages character data, relationships, and canonical constraints
"""
import logging
from typing import Optional, Dict, List, Any
from datetime import datetime

from config.settings import get_settings
from config.logging_config import LOGGER_LORE
from database import get_neo4j_connection, get_redis_connection

logger = logging.getLogger(LOGGER_LORE)


class LoreEngine:
    """
    The Character Lore Engine provides canonical truth about mythology characters.
    
    It manages:
    - Character attributes and traits
    - Lineage and relationships
    - Boons and curses
    - Power constraints and weapon compatibility
    """
    
    def __init__(self):
        self.neo4j = None
        self.redis = None
        self.cache_ttl = 3600  # 1 hour default cache
    
    async def initialize(self) -> None:
        """Initialize the lore engine connections"""
        self.neo4j = await get_neo4j_connection()
        self.redis = await get_redis_connection()
        logger.info("Lore Engine initialized")
    
    async def get_character(
        self, 
        character_id: str, 
        use_cache: bool = True
    ) -> Optional[Dict[str, Any]]:
        """
        Get complete character data from the graph
        
        Args:
            character_id: The character's unique identifier
            use_cache: Whether to use cached data
        
        Returns:
            Character data dictionary or None if not found
        """
        # Try cache first
        if use_cache:
            cached = await self.redis.get_character(character_id)
            if cached:
                return cached
        
        # Query from Neo4j
        character = await self.neo4j.get_character(character_id)
        if not character:
            return None
        
        # Enrich with relationships
        relationships = await self.neo4j.get_character_relationships(character_id)
        character["relationships"] = relationships
        
        # Get lineage
        lineage = await self.neo4j.get_lineage(character_id)
        character["lineage"] = lineage
        
        # Get boons and curses
        supernatural = await self.neo4j.get_boons_and_curses(character_id)
        character["boons"] = supernatural["boons"]
        character["curses"] = supernatural["curses"]
        
        # Cache the result
        if use_cache:
            await self.redis.set_character(character_id, character)
        
        return character
    
    async def check_weapon_compatibility(
        self, 
        character_id: str, 
        weapon_id: str
    ) -> Dict[str, Any]:
        """
        Check if a character can wield a specific weapon
        
        Args:
            character_id: Character identifier
            weapon_id: Weapon identifier
        
        Returns:
            Compatibility result with reason and prerequisites
        """
        result = await self.neo4j.validate_weapon_compatibility(character_id, weapon_id)
        return result
    
    async def get_relationships(
        self, 
        character_id: str,
        relationship_type: Optional[str] = None
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get relationships for a character
        
        Args:
            character_id: Character identifier
            relationship_type: Optional filter for specific relationship type
        
        Returns:
            Dictionary of relationship types to lists of related characters
        """
        relationships = await self.neo4j.get_character_relationships(character_id)
        
        if relationship_type:
            filtered = {}
            if relationship_type in relationships:
                filtered[relationship_type] = relationships[relationship_type]
            return filtered
        
        return relationships
    
    async def get_lineage(
        self, 
        character_id: str
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get ancestors and descendants of a character
        
        Args:
            character_id: Character identifier
        
        Returns:
            Dictionary with 'ancestors' and 'descendants' lists
        """
        return await self.neo4j.get_lineage(character_id)
    
    async def get_supernatural_effects(
        self, 
        character_id: str
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all boons and curses affecting a character
        
        Args:
            character_id: Character identifier
        
        Returns:
            Dictionary with 'boons' and 'curses' lists
        """
        return await self.neo4j.get_boons_and_curses(character_id)
    
    async def validate_character_action(
        self, 
        character_id: str, 
        action_type: str,
        target_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Validate if a character can perform a specific action based on lore
        
        Args:
            character_id: Character performing the action
            action_type: Type of action (e.g., "attack_unarmed")
            target_id: Optional target of the action
        
        Returns:
            Validation result with allowed status and reason
        """
        character = await self.get_character(character_id)
        if not character:
            return {"valid": False, "reason": "Character not found"}
        
        # Check constraints
        constraints = character.get("constraints", {})
        
        # Specific constraint checks
        if action_type == "attack_unarmed" and constraints.get("cannot_attack_unarmed"):
            return {
                "valid": False,
                "reason": "Character cannot attack unarmed opponents",
                "constraint": "cannot_attack_unarmed"
            }
        
        if action_type == "refuse_alms" and constraints.get("cannot_refuse_alms"):
            return {
                "valid": False,
                "reason": "Character cannot refuse to give alms",
                "constraint": "cannot_refuse_alms"
            }
        
        # Check for relevant curses
        curses = character.get("curses", [])
        for curse in curses:
            curse_type = curse.get("type", "")
            trigger = curse.get("trigger", "")
            
            if trigger and trigger in action_type:
                return {
                    "valid": False,
                    "reason": f"Curse triggered: {curse.get('name', 'Unknown')}",
                    "curse": curse
                }
        
        return {"valid": True, "reason": "Action permitted by lore"}
    
    async def create_character(
        self,
        character_id: str,
        name: str,
        properties: Dict[str, Any]
    ) -> None:
        """
        Create a new character in the graph
        
        Args:
            character_id: Unique character identifier
            name: Character name
            properties: Additional character properties
        """
        await self.neo4j.create_character_node(character_id, name, properties)
        
        # Invalidate any related cache
        await self.redis.delete(f"character:{character_id}")
        
        logger.info(f"Created character: {character_id} ({name})")
    
    async def create_relationship(
        self,
        from_id: str,
        to_id: str,
        relationship_type: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Create a relationship between two characters
        
        Args:
            from_id: Source character ID
            to_id: Target character ID
            relationship_type: Type of relationship
            properties: Optional relationship properties
        """
        await self.neo4j.create_relationship(from_id, to_id, relationship_type, properties)
        
        # Invalidate cache for both characters
        await self.redis.delete(f"character:{from_id}")
        await self.redis.delete(f"character:{to_id}")
        
        logger.info(f"Created {relationship_type}: {from_id} -> {to_id}")
    
    async def invalidate_character_cache(self, character_id: str) -> None:
        """Invalidate cached character data"""
        await self.redis.invalidate_character(character_id)


# Engine singleton
_lore_engine: Optional[LoreEngine] = None


def get_lore_engine() -> LoreEngine:
    """Get or create the Lore Engine singleton"""
    global _lore_engine
    if _lore_engine is None:
        _lore_engine = LoreEngine()
    return _lore_engine

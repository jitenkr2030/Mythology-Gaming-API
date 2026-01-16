"""
Mythology Gaming API - Neo4j Connection Manager
Handles graph database connections for the Character Lore Engine
"""
import logging
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from neo4j import AsyncGraphDatabase, AsyncManagedTransaction
from neo4j.exceptions import Neo4jError, AuthError

from config.settings import get_settings
from config.logging_config import LOGGER_DB

logger = logging.getLogger(LOGGER_DB)


class Neo4jConnection:
    """
    Manages Neo4j database connections and provides query methods
    for the Character Lore Engine
    """
    
    def __init__(self, uri: str, user: str, password: str, database: str = "mythology"):
        self.uri = uri
        self.user = user
        self.password = password
        self.database = database
        self._driver = None
        self._connected = False
    
    async def connect(self) -> None:
        """Establish connection to Neo4j database"""
        try:
            self._driver = AsyncGraphDatabase.driver(
                self.uri,
                auth=(self.user, self.password)
            )
            # Verify connection
            await self._driver.verify_connectivity()
            self._connected = True
            logger.info(f"Connected to Neo4j at {self.uri} (database: {self.database})")
        except AuthError as e:
            logger.error(f"Neo4j authentication failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise
    
    async def close(self) -> None:
        """Close the database connection"""
        if self._driver:
            await self._driver.close()
            self._connected = False
            logger.info("Neo4j connection closed")
    
    async def execute_query(
        self, 
        query: str, 
        parameters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute a Cypher query and return results
        
        Args:
            query: Cypher query string
            parameters: Query parameters dictionary
        
        Returns:
            List of result records as dictionaries
        """
        if not self._connected:
            raise RuntimeError("Not connected to Neo4j")
        
        async with self._driver.session(database=self.database) as session:
            try:
                result = await session.run(query, parameters)
                records = await result.data()
                return records
            except Neo4jError as e:
                logger.error(f"Neo4j query error: {e}")
                raise
    
    async def execute_transaction(
        self, 
        tx_func
    ) -> Any:
        """
        Execute a transactional function
        
        Args:
            tx_func: Async function accepting transaction as parameter
        
        Returns:
            Transaction function result
        """
        if not self._connected:
            raise RuntimeError("Not connected to Neo4j")
        
        async with self._driver.session(database=self.database) as session:
            return await session.execute_read(tx_func)
    
    # Character Lore Engine specific methods
    
    async def get_character(self, character_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve character node and properties"""
        query = """
        MATCH (c:Character {id: $character_id})
        RETURN c
        """
        results = await self.execute_query(query, {"character_id": character_id})
        return results[0]["c"] if results else None
    
    async def get_character_relationships(
        self, 
        character_id: str
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all relationships for a character grouped by type
        
        Returns:
            Dictionary with relationship types as keys and list of related nodes as values
        """
        query = """
        MATCH (c:Character {id: $character_id})-[r]->(other)
        RETURN type(r) as rel_type, other.id as other_id, other.name as other_name, properties(r) as props
        UNION
        MATCH (other)-[r]->(c:Character {id: $character_id})
        RETURN type(r) as rel_type, other.id as other_id, other.name as other_name, properties(r) as props
        """
        results = await self.execute_query(query, {"character_id": character_id})
        
        relationships = {}
        for record in results:
            rel_type = record["rel_type"]
            if rel_type not in relationships:
                relationships[rel_type] = []
            relationships[rel_type].append({
                "id": record["other_id"],
                "name": record["other_name"],
                **record["props"]
            })
        
        return relationships
    
    async def get_lineage(self, character_id: str) -> Dict[str, List[Dict[str, Any]]]:
        """Get ancestors and descendants of a character"""
        ancestors_query = """
        MATCH (c:Character {id: $character_id})<-[:CHILD_OF*]-(ancestor)
        WITH ancestor, length((ancestor)-[:CHILD_OF*]->(c)) as depth
        ORDER BY depth DESC
        RETURN collect({id: ancestor.id, name: ancestor.name, generation: depth}) as ancestors
        """
        descendants_query = """
        MATCH (c:Character {id: $character_id})-[:CHILD_OF*]->(descendant)
        WITH descendant, length((c)-[:CHILD_OF*]->(descendant)) as depth
        ORDER BY depth ASC
        RETURN collect({id: descendant.id, name: descendant.name, generation: depth}) as descendants
        """
        
        ancestors = await self.execute_query(ancestors_query, {"character_id": character_id})
        descendants = await self.execute_query(descendants_query, {"character_id": character_id})
        
        return {
            "ancestors": ancestors[0]["ancestors"] if ancestors else [],
            "descendants": descendants[0]["descendants"] if descendants else []
        }
    
    async def get_boons_and_curses(self, character_id: str) -> Dict[str, List[Dict[str, Any]]]:
        """Get all boons and curses affecting a character"""
        query = """
        MATCH (c:Character {id: $character_id})-[r:BOON_CURSE]->(effect)
        WHERE type(r) IN ['CURSED_BY', 'GRANTED_BOOON', 'AFFECTED_BY']
        RETURN type(r) as effect_type, effect.id as effect_id, effect.name as effect_name, 
               effect.description as description, r as conditions
        """
        results = await self.execute_query(query, {"character_id": character_id})
        
        boons = []
        curses = []
        for record in results:
            effect_data = {
                "id": record["effect_id"],
                "name": record["effect_name"],
                "description": record["description"],
                **dict(record["conditions"])
            }
            if "BOON" in record["effect_type"]:
                boons.append(effect_data)
            else:
                curses.append(effect_data)
        
        return {"boons": boons, "curses": curses}
    
    async def validate_weapon_compatibility(
        self, 
        character_id: str, 
        weapon_id: str
    ) -> Dict[str, Any]:
        """
        Check if a character can wield a specific weapon based on lore constraints
        """
        query = """
        MATCH (c:Character {id: $character_id})
        MATCH (w:Astra {id: $weapon_id})
        
        OPTIONAL MATCH (c)-[:CAN_WIELD]->(w)
        OPTIONAL MATCH (c)-[:RESTRICTED_FROM]->(w)
        OPTIONAL MATCH (w)-[:REQUIRES]->(prereq:Astra)
        OPTIONAL MATCH (c)-[:HAS_WEAPON]->(prereq)
        
        RETURN 
            CASE WHEN (c)-[:CAN_WIELD]->(w) THEN true ELSE false END as can_wield,
            CASE WHEN (c)-[:RESTRICTED_FROM]->(w) THEN true ELSE false END as restricted,
            prereq.id as prereq_id,
            prereq.name as prereq_name,
            CASE WHEN (c)-[:HAS_WEAPON]->(prereq) THEN true ELSE false END as has_prereq
        """
        results = await self.execute_query(query, {"character_id": character_id, "weapon_id": weapon_id})
        
        if not results:
            return {"valid": False, "reason": "Character or weapon not found"}
        
        record = results[0]
        
        if record["restricted"]:
            return {
                "valid": False,
                "reason": f"Character is restricted from wielding {weapon_id}",
                "can_wield": False,
                "restricted": True
            }
        
        if record["prereq_id"] and not record["has_prereq"]:
            return {
                "valid": False,
                "reason": f"Must first wield {record['prereq_name']} ({record['prereq_id']})",
                "can_wield": False,
                "requires_prerequisite": True,
                "prerequisite": {"id": record["prereq_id"], "name": record["prereq_name"]}
            }
        
        return {
            "valid": True,
            "reason": "Weapon compatibility verified",
            "can_wield": True,
            "restricted": False
        }
    
    async def create_character_node(
        self, 
        character_id: str, 
        name: str, 
        properties: Dict[str, Any]
    ) -> None:
        """Create a new character node in the graph"""
        query = """
        MERGE (c:Character {id: $character_id})
        SET c.name = $name, c += $properties
        RETURN c
        """
        await self.execute_query(query, {
            "character_id": character_id,
            "name": name,
            "properties": properties
        })
        logger.info(f"Created character node: {character_id} ({name})")
    
    async def create_relationship(
        self, 
        from_id: str, 
        to_id: str, 
        rel_type: str, 
        properties: Optional[Dict[str, Any]] = None
    ) -> None:
        """Create a relationship between two nodes"""
        query = f"""
        MATCH (a {{id: $from_id}})
        MATCH (b {{id: $to_id}})
        MERGE (a)-[r:{rel_type}]->(b)
        SET r += $properties
        RETURN r
        """
        await self.execute_query(query, {
            "from_id": from_id,
            "to_id": to_id,
            "properties": properties or {}
        })
        logger.info(f"Created {rel_type} relationship: {from_id} -> {to_id}")


# Connection singleton
_neo4j_connection: Optional[Neo4jConnection] = None


async def get_neo4j_connection() -> Neo4jConnection:
    """
    Get or create the Neo4j connection singleton
    """
    global _neo4j_connection
    
    if _neo4j_connection is None:
        settings = get_settings()
        _neo4j_connection = Neo4jConnection(
            uri=settings.neo4j.uri,
            user=settings.neo4j.user,
            password=settings.neo4j.password,
            database=settings.neo4j.database
        )
        await _neo4j_connection.connect()
    
    return _neo4j_connection


async def init_neo4j_connection() -> Neo4jConnection:
    """Initialize Neo4j connection during application startup"""
    return await get_neo4j_connection()


async def close_neo4j_connection() -> None:
    """Close Neo4j connection during application shutdown"""
    global _neo4j_connection
    if _neo4j_connection:
        await _neo4j_connection.close()
        _neo4j_connection = None

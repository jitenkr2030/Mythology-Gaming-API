#!/usr/bin/env python3
"""
Mythology Gaming API - Seed Data Script
Populates the database with sample mythology data
"""
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Any

from config.settings import get_settings
from config.logging_config import configure_logging
from database import (
    get_neo4j_connection,
    get_postgres_connection,
    close_neo4j_connection,
    close_postgres_connection,
)

# Configure logging
configure_logging(level=logging.INFO)
logger = logging.getLogger(__name__)


# Character data for seeding
MAHABHARATA_CHARACTERS = [
    {
        "id": "shantanu",
        "name": "Shantanu",
        "species": "Human",
        "known_as": ["King of Hastinapur"],
        "traits": {"wisdom": 0.9, "compassion": 0.85},
        "constraints": {},
        "properties": {
            "title": "King of Hastinapur",
            "reign": "Ancient era"
        }
    },
    {
        "id": "ganga",
        "name": "Ganga",
        "species": "River Goddess",
        "known_as": ["Goddess Ganga"],
        "traits": {"divine_power": 1.0, "fury": 0.7},
        "constraints": {},
        "properties": {
            "deity": "River Ganga",
            "origin": "Heaven"
        }
    },
    {
        "id": "bhishma",
        "name": "Bhishma",
        "species": "Human",
        "known_as": ["Devavrata", "Gangaputra"],
        "traits": {"loyalty": 1.0, "wisdom": 0.95, "strength": 0.9},
        "constraints": {
            "cannot_attack_unarmed": True,
            "can_choose_death_time": True
        },
        "properties": {
            "title": "Grandfather of the Kuruas",
            "boon": "Iccha-mrityu (death at will)"
        }
    },
    {
        "id": "dhritarashtra",
        "name": "Dhritarashtra",
        "species": "Human",
        "known_as": ["King of Hastinapur"],
        "traits": {"attachment": 0.8, "wisdom": 0.7, "bias": 0.9},
        "constraints": {},
        "properties": {
            "title": "Blind King",
            "children": ["duryodhana", "dushasana", "100_kauravas"]
        }
    },
    {
        "id": "pandu",
        "name": "Pandu",
        "species": "Human",
        "known_as": ["King of Hastinapur"],
        "traits": {"honor": 0.85, "regret": 0.8},
        "constraints": {"cannot_bear_arms": True},
        "properties": {
            "title": "Exiled King",
            "curse": "Death if he bears arms"
        }
    },
    {
        "id": "kunti",
        "name": "Kunti",
        "species": "Human",
        "known_as": ["Pritha"],
        "traits": {"wisdom": 0.9, "devotion": 0.85, "secrecy": 0.7},
        "constraints": {},
        "properties": {
            "mother_of": ["yudhishthira", "bhima", "arjuna", "nakula", "sahadeva", "karna"]
        }
    },
    {
        "id": "madri",
        "name": "Madri",
        "species": "Human",
        "known_as": ["Madri"],
        "traits": {"beauty": 0.8, "devotion": 0.85},
        "constraints": {},
        "properties": {
            "mother_of": ["nakula", "sahadeva"]
        }
    },
    {
        "id": "karna",
        "name": "Karna",
        "species": "Human (Suryaputra)",
        "known_as": ["Radheya", "Anga Raj", "Suryaputra"],
        "traits": {"generosity": 0.95, "pride": 0.85, "loyalty": 0.9, "skill": 1.0},
        "constraints": {
            "cannot_refuse_alms": True,
            "forgets_mantras_under_curse": True
        },
        "properties": {
            "father": "Surya",
            "mother": "Kunti",
            "adopted_father": "Radheya (Adhiratha)",
            "boon": "Kavach and Kundal",
            "curse": "Parashurama's curse (forgets mantras at crucial moment)"
        }
    },
    {
        "id": "arjuna",
        "name": "Arjuna",
        "species": "Human",
        "known_as": ["Dhananjaya", "Partha", "Gudakesha"],
        "traits": {"skill": 1.0, "devotion": 0.95, "focus": 0.9},
        "constraints": {},
        "properties": {
            "father": "Indra",
            "mother": "Kunti",
            "weapon": "Gandiva",
            "guru": ["Drona", "Parashurama", "Krishna"]
        }
    },
    {
        "id": "yudhishthira",
        "name": "Yudhishthira",
        "species": "Human",
        "known_as": ["Dharma Raja"],
        "traits": {"truth": 1.0, "patience": 0.95, "justice": 0.9},
        "constraints": {},
        "properties": {
            "father": "Yama (Dharma)",
            "mother": "Kunti"
        }
    },
    {
        "id": "bhima",
        "name": "Bhima",
        "species": "Human",
        "known_as": ["Vayuputra", "Bhimasena"],
        "traits": {"strength": 1.0, "fury": 0.8, "loyalty": 0.95},
        "constraints": {},
        "properties": {
            "father": "Vayu",
            "mother": "Kunti"
        }
    },
    {
        "id": "nakula",
        "name": "Nakula",
        "species": "Human",
        "known_as": ["Ashvatthama's twin"],
        "traits": {"skill": 0.8, "beauty": 0.85},
        "constraints": {},
        "properties": {
            "father": "Asvins",
            "mother": "Madri"
        }
    },
    {
        "id": "sahadeva",
        "name": "Sahadeva",
        "species": "Human",
        "known_as": ["Nakula's twin"],
        "traits": {"wisdom": 0.85, "diplomacy": 0.8},
        "constraints": {},
        "properties": {
            "father": "Asvins",
            "mother": "Madri"
        }
    },
    {
        "id": "duryodhana",
        "name": "Duryodhana",
        "species": "Human",
        "known_as": ["Suyodhana"],
        "traits": {"ambition": 0.95, "jealousy": 1.0, "skill": 0.7},
        "constraints": {},
        "properties": {
            "father": "Dhritarashtra",
            "mother": "Gandhari"
        }
    },
    {
        "id": "dushasana",
        "name": "Dushasana",
        "species": "Human",
        "known_as": ["Dushasana"],
        "traits": {"loyalty": 0.9, "cruelty": 0.8},
        "constraints": {},
        "properties": {
            "father": "Dhritarashtra",
            "mother": "Gandhari"
        }
    },
    {
        "id": "draupadi",
        "name": "Draupadi",
        "species": "Human",
        "known_as": ["Krishnaa", "Yajnaseni"],
        "traits": {"fury": 0.95, "devotion": 0.9, "courage": 0.85},
        "constraints": {},
        "properties": {
            "father": "Drupada",
            "mother": "Kriti",
            "married_to": ["yudhishthira", "bhima", "arjuna", "nakula", "sahadeva"]
        }
    },
    {
        "id": "drona",
        "name": "Drona",
        "species": "Human",
        "known_as": ["Dronacharya"],
        "traits": {"skill": 0.95, "duty": 0.9},
        "constraints": {},
        "properties": {
            "guru_of": ["arjuna", "bhima", "karna", "duryodhana", "ashvatthama"]
        }
    },
    {
        "id": "krishna",
        "name": "Krishna",
        "species": "Divine (Avatar of Vishnu)",
        "known_as": ["Vasudeva", "Madhava", "Hari"],
        "traits": {"wisdom": 1.0, "skill": 1.0, "divine_power": 1.0},
        "constraints": {},
        "properties": {
            "role": "Charioteer, Strategist, Avatar of Vishnu",
            "weapon": "Sudarshana Chakra",
            "conch": "Panchajanya"
        }
    }
]

# Weapons for seeding
WEAPONS = [
    {
        "id": "gandiva",
        "name": "Gandiva",
        "type": "Bow",
        "properties": {
            "description": "Divine bow of Arjuna",
            "creator": "Brahma",
            "special_ability": "Unlimited arrows"
        }
    },
    {
        "id": "brahmastra",
        "name": "Brahmastra",
        "type": "Divine Weapon",
        "properties": {
            "description": "Ultimate weapon created by Brahma",
            "requires": "Knowledge of mantra",
            "destructive_power": "Massive"
        }
    },
    {
        "id": "pinaka",
        "name": "Pinaka",
        "type": "Bow",
        "properties": {
            "description": "Bow of Shiva",
            "owner": "Shiva (originally), Parashurama"
        }
    },
    {
        "id": "kavach",
        "name": "Kavach",
        "type": "Armor",
        "properties": {
            "description": "Divine golden armor",
            "granted_by": "Surya",
            "power": "Invulnerability"
        }
    },
    {
        "id": "kundal",
        "name": "Kundal",
        "type": "Earrings",
        "properties": {
            "description": "Divine earrings",
            "granted_by": "Surya",
            "power": "Indivisible"
        }
    },
    {
        "id": "vasavi_shakti",
        "name": "Vasavi Shakti",
        "type": "Divine Weapon",
        "properties": {
            "description": "Divine dart granted by Indra",
            "power": "Kills any enemy (single use)",
            "owner": "Karna"
        }
    }
]


async def seed_neo4j(neo4j):
    """Seed Neo4j graph database with mythology data"""
    logger.info("Seeding Neo4j database...")
    
    # Create character nodes
    for character in MAHABHARATA_CHARACTERS:
        await neo4j.create_character_node(
            character_id=character["id"],
            name=character["name"],
            properties=character.get("properties", {})
        )
        logger.info(f"Created character: {character['name']}")
    
    # Create weapon nodes
    for weapon in WEAPONS:
        await neo4j.execute_query(
            """
            MERGE (w:Astra {id: $id})
            SET w.name = $name, w.type = $type, w += $properties
            """,
            {
                "id": weapon["id"],
                "name": weapon["name"],
                "type": weapon["type"],
                "properties": weapon.get("properties", {})
            }
        )
        logger.info(f"Created weapon: {weapon['name']}")
    
    # Create relationships
    relationships = [
        # Lineage
        ("ganga", "bhishma", "CHILD_OF", {}),
        ("shantanu", "bhishma", "CHILD_OF", {}),
        ("dhritarashtra", "duryodhana", "CHILD_OF", {}),
        ("dhritarashtra", "dushasana", "CHILD_OF", {}),
        ("dhritarashtra", "100_kauravas", "CHILD_OF", {}),
        ("pandu", "yudhishthira", "CHILD_OF", {}),
        ("pandu", "bhima", "CHILD_OF", {}),
        ("pandu", "arjuna", "CHILD_OF", {}),
        ("kunti", "yudhishthira", "CHILD_OF", {}),
        ("kunti", "bhima", "CHILD_OF", {}),
        ("kunti", "arjuna", "CHILD_OF", {}),
        ("kunti", "karna", "CHILD_OF", {"secret": True}),
        ("pandu", "nakula", "CHILD_OF", {}),
        ("pandu", "sahadeva", "CHILD_OF", {}),
        ("madri", "nakula", "CHILD_OF", {}),
        ("madri", "sahadeva", "CHILD_OF", {}),
        ("draupadi", "married_to", "yudhishthira", {}),
        ("draupadi", "married_to", "bhima", {}),
        ("draupadi", "married_to", "arjuna", {}),
        ("draupadi", "married_to", "nakula", {}),
        ("draupadi", "married_to", "sahadeva", {}),
        
        # Guru-Shishya
        ("drona", "arjuna", "GURU_OF", {"expertise": "Archery"}),
        ("drona", "bhima", "GURU_OF", {"expertise": "Weaponry"}),
        ("drona", "karna", "GURU_OF", {"expertise": "Archery"}),
        ("parashurama", "karna", "GURU_OF", {"expertise": "Divine weapons"}),
        ("parashurama", "arjuna", "GURU_OF", {"expertise": "Archery"}),
        ("krishna", "arjuna", "GURU_OF", {"expertise": "Spiritual wisdom"}),
        
        # Alliances and loyalties
        ("karna", "duryodhana", "LOYAL_TO", {}),
        ("karna", "duryodhana", "ALLY_OF", {}),
        ("bhima", "duryodhana", "ENEMY_OF", {}),
        ("arjuna", "duryodhana", "ENEMY_OF", {}),
        ("yudhishthira", "duryodhana", "ENEMY_OF", {}),
        ("dushasana", "duryodhana", "LOYAL_TO", {}),
        
        # Divine boons and curses
        ("karna", "parashurama", "CURSED_BY", {
            "trigger": "lie_about_identity",
            "effect": "forgets_mantras_at_crucial_moment"
        }),
        ("karna", "surya", "GRANTED_BOOON", {
            "boon": "kavach_kundal",
            "effect": "invulnerability"
        }),
        ("bhishma", "parashurama", "CURSED_BY", {
            "trigger": "battle_with_guru",
            "effect": "temporary_loss_of_power"
        }),
        
        # Weapon wielding
        ("arjuna", "gandiva", "CAN_WIELD", {}),
        ("arjuna", "brahmastra", "CAN_WIELD", {"requires": "mantra_knowledge"}),
        ("karna", "vasavi_shakti", "CAN_WIELD", {}),
        ("karna", "kavach", "HAS_WEAPON", {}),
        ("karna", "kundal", "HAS_WEAPON", {}),
        ("arjuna", "pinaka", "CAN_WIELD", {"requires": "shiva_blessing"}),
        
        # Restrictions
        ("bhishma", "brahmastra", "RESTRICTED_FROM", {"reason": "Grandfather of both sides"}),
        ("drona", "brahmastra", "CAN_WIELD", {})
    ]
    
    for from_id, to_id, rel_type, props in relationships:
        await neo4j.create_relationship(from_id, to_id, rel_type, props)
        logger.debug(f"Created {rel_type}: {from_id} -> {to_id}")
    
    logger.info("Neo4j seeding complete!")


async def seed_postgres(postgres):
    """Seed PostgreSQL database with timeline events and dependencies"""
    logger.info("Seeding PostgreSQL database...")
    
    async with postgres.get_session() as session:
        # Create timeline dependencies
        from database.postgres_conn import TimelineDependency
        
        dependencies = [
            # Birth prerequisites
            TimelineDependency(
                event_id="birth_karna",
                prerequisite_event_id="kunti_reveals_secret",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="birth_pandavas",
                prerequisite_event_id="pandu_marries_kunti",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="birth_kauravas",
                prerequisite_event_id="dhritarashtra_marries_gandhari",
                dependency_type="required"
            ),
            
            # War prerequisites
            TimelineDependency(
                event_id="maharathi_test",
                prerequisite_event_id="guru_drona_test",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="dice_game",
                prerequisite_event_id="maharathi_test",
                dependency_type="blocking"
            ),
            TimelineDependency(
                event_id="exile_dice",
                prerequisite_event_id="dice_game",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="exile_completed",
                prerequisite_event_id="exile_dice",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="exile_completed",
                prerequisite_event_id="12_years_passed",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="war_begins",
                prerequisite_event_id="exile_completed",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="war_begins",
                prerequisite_event_id="uggrahana_failed",
                dependency_type="required"
            ),
            
            # Karna's death prerequisites
            TimelineDependency(
                event_id="karna_death",
                prerequisite_event_id="arjuna_gains_divine_weapon",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="karna_death",
                prerequisite_event_id="karna_loses_chariot",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="karna_death",
                prerequisite_event_id="karna_forgets_mantra",
                dependency_type="optional"
            ),
            
            # Abhimanyu's death
            TimelineDependency(
                event_id="abhimanyu_death",
                prerequisite_event_id="chakravyuh_formed",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="abhimanyu_death",
                prerequisite_event_id="abhimanyu_enters_alone",
                dependency_type="required"
            ),
            
            # War end
            TimelineDependency(
                event_id="war_ends",
                prerequisite_event_id="karna_death",
                dependency_type="optional"
            ),
            TimelineDependency(
                event_id="war_ends",
                prerequisite_event_id="duryodhana_death",
                dependency_type="required"
            ),
            TimelineDependency(
                event_id="war_ends",
                prerequisite_event_id="ashvatthama_last_survivor",
                dependency_type="blocking"
            )
        ]
        
        for dep in dependencies:
            session.add(dep)
        
        logger.info(f"Created {len(dependencies)} timeline dependencies")
    
    logger.info("PostgreSQL seeding complete!")


async def main():
    """Main seeding function"""
    logger.info("=" * 50)
    logger.info("Mythology Gaming API - Database Seeding")
    logger.info("=" * 50)
    
    try:
        # Initialize connections
        neo4j = await get_neo4j_connection()
        postgres = await get_postgres_connection()
        
        # Seed databases
        await seed_neo4j(neo4j)
        await seed_postgres(postgres)
        
        logger.info("=" * 50)
        logger.info("Seeding completed successfully!")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f" Seeding failed: {e}")
        raise
    
    finally:
        # Close connections
        await close_neo4j_connection()
        await close_postgres_connection()


if __name__ == "__main__":
    settings = get_settings()
    asyncio.run(main())

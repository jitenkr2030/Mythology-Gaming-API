"""
Mythology Gaming API - gRPC Server
Provides real-time gameplay integration
"""
import logging
from concurrent import futures
import grpc

from config.settings import get_settings
from config.logging_config import LOGGER_API

logger = logging.getLogger(LOGGER_API)


class MythologyCombatServicer:
    """
    gRPC service for combat-related lore checks.
    Designed for real-time gameplay integration.
    """
    
    async def CheckWeaponCompatibility(self, request, context):
        """Check if a character can wield a weapon in real-time"""
        lore = get_lore_engine()
        
        character_id = request.character_id
        weapon_id = request.weapon_id
        
        result = await lore.check_weapon_compatibility(character_id, weapon_id)
        
        return {
            "valid": result.get("valid", False),
            "can_wield": result.get("can_wield", False),
            "reason": result.get("reason", ""),
            "prerequisite": result.get("prerequisite")
        }
    
    async def CalculateDivineIntervention(self, request, context):
        """Calculate potential divine intervention for an action"""
        dharma = get_dharma_engine()
        
        from engines.dharma_engine import DharmaContext
        context = DharmaContext(
            action_type=request.action_type,
            character_id=request.character_id,
            session_id=request.session_id
        )
        
        result = await dharma.evaluate_action(context)
        
        if result.get("triggers_divine_intervention"):
            return {
                "will_intervene": True,
                "intervention_type": result.get("divine_intervention_type"),
                "narrative_guidance": result.get("recommended_narrative")
            }
        
        return {
            "will_intervene": False,
            "intervention_type": "",
            "narrative_guidance": ""
        }
    
    async def ValidateActionLore(self, request, context):
        """Validate if an action is lore-compliant for a character"""
        lore = get_lore_engine()
        
        result = await lore.validate_character_action(
            request.character_id,
            request.action_type,
            request.target_id
        )
        
        return {
            "allowed": result.get("valid", False),
            "reason": result.get("reason", ""),
            "constraint": result.get("constraint")
        }


class MythologyTimelineServicer:
    """gRPC service for timeline validation"""
    
    async def ValidateEventSequence(self, request, context):
        """Validate if an event can occur given the current timeline state"""
        timeline = get_timeline_engine()
        
        from engines.timeline_engine import TimelineEvent
        event = TimelineEvent(
            event_id=request.event_id,
            name=request.event_name,
            event_type=request.event_type,
            tick=request.tick,
            participants=request.participants
        )
        
        result = await timeline.validate_event(request.session_id, event)
        
        return {
            "status": result.status,
            "reason": result.reason,
            "missing_prerequisites": result.missing_prerequisites
        }
    
    async def GetCanonicalKnowledge(self, request, context):
        """Get what a character should know at this point"""
        return {
            "known_truths": [],
            "unknown_truths": [],
            "suggested_revelations": []
        }


async def serve_grpc(port: int = 50051):
    """Start the gRPC server"""
    server = grpc.aio.server(futures.ThreadPoolExecutor(max_workers=10))
    
    server.add_insecure_port(f'[::]:{port}')
    await server.start()
    
    logger.info(f"gRPC server started on port {port}")
    
    return server

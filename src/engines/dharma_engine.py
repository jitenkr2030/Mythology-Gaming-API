"""
Mythology Gaming API - Dharma Decision Tree Engine
Evaluates actions against the five axes of dharmic ethics
"""
import hashlib
import json
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from config.settings import get_settings
from config.logging_config import LOGGER_DHARMA
from database import get_postgres_connection, get_redis_connection

logger = logging.getLogger(LOGGER_DHARMA)


class DharmaAction(Enum):
    """Predefined action types for dharma evaluation"""
    ATTACK = "attack"
    ATTACK_UNARMED = "attack_unarmed"
    ATTACK_WOMAN = "attack_woman"
    ATTACK_ELDER = "attack_elder"
    ATTACK_GURU = "attack_guru"
    KILL = "kill"
    SPEAK_TRUTH = "speak_truth"
    LIE = "lie"
    HALF_TRUTH = "half_truth"
    DECEIVE = "deceive"
    SHOW_MERCY = "show_mercy"
    SHOW_CRUELTY = "show_cruelty"
    SPARE_LIFE = "spare_life"
    EXECUTE = "execute"
    KEEP_PROMISE = "keep_promise"
    BREAK_PROMISE = "break_promise"
    PERFORM_DUTY = "perform_duty"
    NEGLECT_DUTY = "neglect_duty"
    PUNISH_GUILTY = "punish_guilty"
    PUNISH_INNOCENT = "punish_innocent"
    PROTECT_WEAK = "protect_weak"
    IGNORE_INJUSTICE = "ignore_injustice"


@dataclass
class DharmaContext:
    """Context for dharma evaluation"""
    action_type: str
    character_id: str
    session_id: str
    
    # Role modifiers
    role: str = "warrior"
    age: str = "adult"
    
    # Situational context
    in_war: bool = False
    in_exile: bool = False
    under_vow: bool = False
    promise_made: bool = False
    
    # Relationship context
    target_relationship: str = "enemy"
    target_is_weaponless: bool = False
    target_is_incapacitated: bool = False
    
    # Knowledge
    knows_full_truth: bool = True
    acting_in_self_defense: bool = False
    
    # Divine context
    divine_command_received: bool = False


@dataclass
class AxisResult:
    """Result of evaluation for a single axis"""
    axis: str
    score: float
    weight: float
    assessment: str
    reasoning: str


class DharmaEngine:
    """
    The Dharma Decision Tree Engine evaluates player actions against
    the five core axes of Indian ethical philosophy.
    """
    
    def __init__(self):
        self.postgres = None
        self.redis = None
        self.settings = get_settings()
    
    async def initialize(self) -> None:
        """Initialize the dharma engine connections"""
        self.postgres = await get_postgres_connection()
        self.redis = await get_redis_connection()
        logger.info("Dharma Engine initialized")
    
    def _calculate_context_hash(self, context: DharmaContext) -> str:
        """Create a hash for caching dharma decisions"""
        context_dict = {
            "action": context.action_type,
            "role": context.role,
            "age": context.age,
            "war": context.in_war,
            "exile": context.in_exile,
            "vow": context.under_vow,
            "promise": context.promise_made,
            "target_rel": context.target_relationship,
            "weaponless": context.target_is_weaponless,
            "incapacitated": context.target_is_incapacitated,
            "knows_truth": context.knows_full_truth,
            "self_defense": context.acting_in_self_defense
        }
        context_str = json.dumps(context_dict, sort_keys=True)
        return hashlib.md5(context_str.encode()).hexdigest()[:12]
    
    async def evaluate_action(
        self, 
        context: DharmaContext
    ) -> Dict[str, Any]:
        """
        Evaluate an action against dharmic principles
        
        Args:
            context: The dharma evaluation context
        
        Returns:
            Complete evaluation result with axis scores and recommendations
        """
        # Check cache
        context_hash = self._calculate_context_hash(context)
        cache_key = f"dharma:{context.action_type}:{context_hash}"
        cached = await self.redis.get(cache_key)
        if cached:
            return cached
        
        # Evaluate each axis
        satya = self._evaluate_satya(context)
        kartavya = self._evaluate_kartavya(context)
        karuna = self._evaluate_karuna(context)
        ahimsa = self._evaluate_ahimsa(context)
        nyaya = self._evaluate_nyaya(context)
        
        # Calculate net karma
        weights = self.settings.dharma.default_axis_weights
        net_karma = (
            satya.score * weights["satya"] +
            kartavya.score * weights["kartavya"] +
            karuna.score * weights["karuna"] +
            ahimsa.score * weights["ahimsa"] +
            nyaya.score * weights["nyaya"]
        ) / sum(weights.values())
        
        # Determine overall assessment
        assessment = self._get_assessment(net_karma, context)
        
        # Check for divine intervention
        divine_intervention = None
        if net_karma <= self.settings.dharma.divine_intervention_threshold:
            divine_intervention = self._trigger_divine_intervention(context, net_karma)
        
        # Build result
        result = {
            "valid": assessment != "Adharmic",
            "character_id": context.character_id,
            "action_type": context.action_type,
            "axes": {
                "satya": {"score": satya.score, "assessment": satya.assessment, "reasoning": satya.reasoning},
                "kartavya": {"score": kartavya.score, "assessment": kartavya.assessment, "reasoning": kartavya.reasoning},
                "karuna": {"score": karuna.score, "assessment": karuna.assessment, "reasoning": karuna.reasoning},
                "ahimsa": {"score": ahimsa.score, "assessment": ahimsa.assessment, "reasoning": ahimsa.reasoning},
                "nyaya": {"score": nyaya.score, "assessment": nyaya.assessment, "reasoning": nyaya.reasoning}
            },
            "net_karma": net_karma,
            "assessment": assessment,
            "triggers_divine_intervention": divine_intervention is not None,
            "divine_intervention_type": divine_intervention["type"] if divine_intervention else None,
            "future_consequences": self._predict_consequences(net_karma, context),
            "recommended_narrative": self._get_narrative_guidance(net_karma, context),
            "lore_references": self._get_lore_references(context.action_type)
        }
        
        # Cache the result
        await self.redis.set_dharma_decision(
            context.action_type, 
            context_hash, 
            result, 
            ttl=300
        )
        
        return result
    
    def _evaluate_satya(self, context: DharmaContext) -> AxisResult:
        """Evaluate truthfulness (Satya)"""
        score = 0.0
        reasoning = ""
        
        if context.action_type in ["speak_truth", "speak_whole_truth"]:
            score = 1.0
            reasoning = "Speaking complete truth upholds Satya"
        elif context.action_type == "half_truth":
            score = 0.0
            reasoning = "Partial truth is neither fully truthful nor deceptive"
        elif context.action_type in ["lie", "deceive"]:
            score = -1.0
            reasoning = "Deliberate falsehood violates Satya"
        else:
            score = 0.5
            reasoning = "Action does not directly relate to truthfulness"
        
        # Role modifier: Sage's words have extra weight
        if context.role == "sage":
            score *= 1.2
            reasoning += " (Sage's words carry extra dharmic weight)"
        
        assessment = "Upholds" if score > 0.3 else ("Violates" if score < -0.3 else "Context-Dependent")
        
        return AxisResult("satya", max(-1.0, min(1.0, score)), 1.0, assessment, reasoning)
    
    def _evaluate_kartavya(self, context: DharmaContext) -> AxisResult:
        """Evaluate duty fulfillment (Kartavya)"""
        score = 0.0
        reasoning = ""
        
        if context.action_type in ["perform_duty", "keep_promise"]:
            score = 1.0
            reasoning = "Fulfilling one's duty upholds Kartavya"
        elif context.action_type in ["neglect_duty", "break_promise"]:
            score = -1.0
            reasoning = "Abandoning duty violates Kartavya"
        elif context.action_type in ["attack", "kill"]:
            if context.in_war:
                score = 0.8
                reasoning = "Warrior's duty to fight in righteous war"
            elif context.acting_in_self_defense:
                score = 0.5
                reasoning = "Self-defense is a valid duty"
            else:
                score = -0.5
                reasoning = "Attacking without cause violates Kartavya"
        
        # Vow modifier
        if context.under_vow:
            score *= 1.5
            reasoning += " (Vow enhances dharmic obligation)"
        
        assessment = "Upholds" if score > 0.3 else ("Violates" if score < -0.3 else "Context-Dependent")
        
        return AxisResult("kartavya", max(-1.0, min(1.0, score)), 1.0, assessment, reasoning)
    
    def _evaluate_karuna(self, context: DharmaContext) -> AxisResult:
        """Evaluate compassion (Karuna)"""
        score = 0.0
        reasoning = ""
        
        if context.action_type in ["show_mercy", "spare_life"]:
            score = 1.0
            reasoning = "Showing mercy demonstrates Karuna"
        elif context.action_type in ["show_cruelty", "execute"]:
            score = -1.0
            reasoning = "Cruelty violates Karuna"
        elif context.action_type == "attack_unarmed":
            score = -0.8
            reasoning = "Attacking defenseless shows no compassion"
        elif context.action_type == "attack_woman":
            score = -0.9
            reasoning = "Attacking women violates Karuna universally"
        
        # Exile modifier
        if context.in_exile:
            score *= 1.2
            reasoning += " (Exile requires heightened compassion)"
        
        assessment = "Upholds" if score > 0.3 else ("Violates" if score < -0.3 else "Context-Dependent")
        
        return AxisResult("karuna", max(-1.0, min(1.0, score)), 1.0, assessment, reasoning)
    
    def _evaluate_ahimsa(self, context: DharmaContext) -> AxisResult:
        """Evaluate non-violence (Ahimsa)"""
        score = 0.0
        reasoning = ""
        
        if context.action_type in ["show_mercy", "spare_life"]:
            score = 0.8
            reasoning = "Spare life upholds Ahimsa"
        elif context.action_type in ["attack", "kill"]:
            if context.acting_in_self_defense:
                score = 0.2
                reasoning = "Self-defense minimally violates Ahimsa"
            elif context.in_war:
                score = 0.0
                reasoning = "War inherently involves violence"
            else:
                score = -1.0
                reasoning = "Unprovoked violence violates Ahimsa"
        elif context.action_type == "attack_unarmed":
            score = -0.9
            reasoning = "Attacking defenseless maximally violates Ahimsa"
        elif context.action_type == "attack_woman":
            score = -1.0
            reasoning = "Attacking women violates Ahimsa absolutely"
        
        # Role modifier
        if context.role == "sage":
            score = max(score, 0.5)
            reasoning += " (Sage must embody Ahimsa)"
        elif context.role == "warrior":
            score += 0.3
            reasoning += " (Warrior's dharma permits regulated violence)"
        
        assessment = "Upholds" if score > 0.3 else ("Violates" if score < -0.3 else "Context-Dependent")
        
        return AxisResult("ahimsa", max(-1.0, min(1.0, score)), 1.0, assessment, reasoning)
    
    def _evaluate_nyaya(self, context: DharmaContext) -> AxisResult:
        """Evaluate justice (Nyaya)"""
        score = 0.0
        reasoning = ""
        
        if context.action_type in ["punish_guilty", "execute_guilty"]:
            score = 1.0
            reasoning = "Punishing the guilty upholds Nyaya"
        elif context.action_type in ["punish_innocent"]:
            score = -1.0
            reasoning = "Punishing innocent violates Nyaya absolutely"
        elif context.action_type in ["attack", "kill"]:
            if context.target_relationship == "enemy" and context.in_war:
                score = 0.6
                reasoning = "Fighting enemy in war serves justice"
            elif context.target_is_weaponless:
                score = -0.7
                reasoning = "Attacking defenseless opponent is unjust"
            else:
                score = 0.2
                reasoning = "Combat in context of conflict may serve justice"
        elif context.action_type == "show_mercy":
            score = 0.5
            reasoning = "Just mercy can be appropriate"
        
        # King modifier
        if context.role == "king":
            score *= 1.2
            reasoning += " (King's judgment carries extra Nyaya weight)"
        
        assessment = "Upholds" if score > 0.3 else ("Violates" if score < -0.3 else "Context-Dependent")
        
        return AxisResult("nyaya", max(-1.0, min(1.0, score)), 1.0, assessment, reasoning)
    
    def _get_assessment(self, net_karma: float, context: DharmaContext) -> str:
        """Get overall dharmic assessment"""
        if net_karma >= 0.5:
            return "Dharmic"
        elif net_karma >= 0.0:
            return "Context-Dependent"
        elif net_karma >= -0.3:
            return "Context-Dependent"
        else:
            return "Adharmic"
    
    def _trigger_divine_intervention(
        self, 
        context: DharmaContext, 
        net_karma: float
    ) -> Optional[Dict[str, Any]]:
        """Generate divine intervention if karma is severely negative"""
        if net_karma > self.settings.dharma.divine_intervention_threshold:
            return None
        
        interventions = {
            "attack_unarmed": {
                "type": "cosmic_disapproval",
                "deity": "Dharma",
                "effect": {"omen": "ill_omen"},
                "narrative": "A divine voice echoes: 'This act shall echo through eternity'"
            },
            "attack_woman": {
                "type": "curse_trigger",
                "deity": "Shakti",
                "effect": {"curse": "warriors_shame"},
                "narrative": "The goddess shudders at this violation"
            },
            "break_promise": {
                "type": "karma_accumulation",
                "deity": "Yama",
                "effect": {"future_burden": "promise_breaker"},
                "narrative": "Yama's ledger records this transgression"
            }
        }
        
        return interventions.get(context.action_type, {
            "type": "general_disapproval",
            "deity": None,
            "effect": {"omen": "ill_omen"},
            "narrative": "A sense of wrongness pervades..."
        })
    
    def _predict_consequences(
        self, 
        net_karma: float, 
        context: DharmaContext
    ) -> List[str]:
        """Predict future consequences based on action and karma"""
        consequences = []
        
        if net_karma < -0.5:
            consequences.append("moral_burden_increases")
            consequences.append("potential_divine_displeasure")
        
        if context.action_type == "break_promise":
            consequences.append("reputation_damage")
            consequences.append("potential_curse")
        
        if context.action_type == "attack_unarmed":
            consequences.append("honor_damage")
            consequences.append("possible_heroic_resistance")
        
        if context.in_war and net_karma < 0:
            consequences.append("righteous_war_status_may_change")
        
        return consequences
    
    def _get_narrative_guidance(
        self, 
        net_karma: float, 
        context: DharmaContext
    ) -> str:
        """Get narrative guidance for the action"""
        if net_karma >= 0.7:
            return "This act shall be remembered as dharmic. Consider highlighting the character's virtue."
        elif net_karma >= 0.3:
            return "This act walks the line of dharma. Explore the character's internal conflict."
        elif net_karma >= -0.3:
            return "This act is morally ambiguous. Show the complexity of the situation."
        elif net_karma >= -0.7:
            return "This act treads on dharma. Consider showing immediate negative consequences."
        else:
            return "This act is adharmic. The consequences shall be severe and lasting."
    
    def _get_lore_references(self, action_type: str) -> List[str]:
        """Get relevant lore references for the action"""
        references = {
            "attack_unarmed": ["Karna's curse from Parashurama", "Arjuna's hesitation at Karna's death"],
            "attack_woman": ["Draupadi's disrobing", "Abhimanyu's death circumstances"],
            "break_promise": ["Pandavas' exile", "Karna's promise to Kunti"],
            "show_mercy": ["Krishna's message of compassion", "Bhishma's mercy on warriors"]
        }
        return references.get(action_type, [])
    
    async def log_action(
        self,
        session_id: str,
        character_id: str,
        action_type: str,
        axis_scores: Dict[str, float],
        net_karma: float,
        context: Optional[Dict[str, Any]] = None,
        is_divine_intervention: bool = False,
        notes: Optional[str] = None
    ) -> None:
        """Log a dharma action to the database"""
        await self.postgres.log_dharma_action(
            session_id=session_id,
            character_id=character_id,
            action_type=action_type,
            axis_scores=axis_scores,
            net_karma=net_karma,
            action_context=context,
            is_divine_intervention=is_divine_intervention,
            notes=notes
        )
    
    async def get_character_karma(
        self, 
        session_id: str, 
        character_id: str
    ) -> float:
        """Get current karma for a character"""
        return await self.postgres.get_character_karma(session_id, character_id)


# Engine singleton
_dharma_engine: Optional[DharmaEngine] = None


def get_dharma_engine() -> DharmaEngine:
    """Get or create the Dharma Engine singleton"""
    global _dharma_engine
    if _dharma_engine is None:
        _dharma_engine = DharmaEngine()
    return _dharma_engine

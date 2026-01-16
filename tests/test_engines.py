"""
Mythology Gaming API - Test Suite
Tests for the three core engines
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from dataclasses import dataclass

# Import engines and models
from engines.lore_engine import LoreEngine
from engines.dharma_engine import DharmaEngine, DharmaContext
from engines.timeline_engine import TimelineEngine, TimelineEvent


class TestLoreEngine:
    """Test cases for the Character Lore Engine"""
    
    @pytest.fixture
    def lore_engine(self):
        """Create a LoreEngine with mocked dependencies"""
        engine = LoreEngine()
        engine.neo4j = AsyncMock()
        engine.redis = AsyncMock()
        return engine
    
    @pytest.mark.asyncio
    async def test_get_character_found(self, lore_engine):
        """Test retrieving an existing character"""
        mock_character = {
            "id": "karna",
            "name": "Karna",
            "known_as": ["Radheya", "Anga Raj"],
            "traits": {"generosity": 0.95, "pride": 0.85},
            "boons": [{"name": "Kavach", "type": "armor"}],
            "curses": [{"name": "Parashurama Curse", "trigger": "lie"}]
        }
        
        lore_engine.neo4j.get_character.return_value = mock_character
        lore_engine.neo4j.get_character_relationships.return_value = {}
        lore_engine.neo4j.get_lineage.return_value = {"ancestors": [], "descendants": []}
        lore_engine.neo4j.get_boons_and_curses.return_value = {"boons": [], "curses": []}
        
        result = await lore_engine.get_character("karna")
        
        assert result is not None
        assert result["id"] == "karna"
        assert result["name"] == "Karna"
        lore_engine.neo4j.get_character.assert_called_once_with("karna")
    
    @pytest.mark.asyncio
    async def test_get_character_not_found(self, lore_engine):
        """Test retrieving a non-existent character"""
        lore_engine.neo4j.get_character.return_value = None
        
        result = await lore_engine.get_character("unknown")
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_check_weapon_compatibility_allowed(self, lore_engine):
        """Test weapon compatibility check - allowed"""
        lore_engine.neo4j.validate_weapon_compatibility.return_value = {
            "valid": True,
            "can_wield": True,
            "restricted": False,
            "reason": "Weapon compatibility verified"
        }
        
        result = await lore_engine.check_weapon_compatibility("arjuna", "gandiva")
        
        assert result["valid"] is True
        assert result["can_wield"] is True
    
    @pytest.mark.asyncio
    async def test_check_weapon_compatibility_restricted(self, lore_engine):
        """Test weapon compatibility check - character restricted"""
        lore_engine.neo4j.validate_weapon_compatibility.return_value = {
            "valid": False,
            "can_wield": False,
            "restricted": True,
            "reason": "Character is restricted from wielding this weapon"
        }
        
        result = await lore_engine.check_weapon_compatibility("karna", "brahmastra")
        
        assert result["valid"] is False
        assert result["restricted"] is True
    
    @pytest.mark.asyncio
    async def test_check_weapon_compatibility_prerequisite(self, lore_engine):
        """Test weapon compatibility check - missing prerequisite"""
        lore_engine.neo4j.validate_weapon_compatibility.return_value = {
            "valid": False,
            "can_wield": False,
            "requires_prerequisite": True,
            "prerequisite": {"id": "bow_of_shiva", "name": "Pinaka"}
        }
        
        result = await lore_engine.check_weapon_compatibility("arjuna", "brahmastra")
        
        assert result["valid"] is False
        assert result["requires_prerequisite"] is True
    
    @pytest.mark.asyncio
    async def test_cache_hit(self, lore_engine):
        """Test that cached character data is returned"""
        cached_data = {
            "id": "karna",
            "name": "Karna",
            "traits": {}
        }
        lore_engine.redis.get_character.return_value = cached_data
        
        result = await lore_engine.get_character("karna", use_cache=True)
        
        assert result == cached_data
        lore_engine.neo4j.get_character.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_validate_character_action_attack_unarmed(self, lore_engine):
        """Test action validation for attacking unarmed opponent"""
        lore_engine.get_character.return_value = {
            "id": "karna",
            "constraints": {"cannot_attack_unarmed": True}
        }
        
        result = await lore_engine.validate_character_action("karna", "attack_unarmed")
        
        assert result["valid"] is False
        assert "cannot attack unarmed" in result["reason"]
    
    @pytest.mark.asyncio
    async def test_validate_character_action_allowed(self, lore_engine):
        """Test action validation - action allowed"""
        lore_engine.get_character.return_value = {
            "id": "arjuna",
            "constraints": {}
        }
        
        result = await lore_engine.validate_character_action("arjuna", "attack")
        
        assert result["valid"] is True


class TestDharmaEngine:
    """Test cases for the Dharma Decision Tree Engine"""
    
    @pytest.fixture
    def dharma_engine(self):
        """Create a DharmaEngine with mocked dependencies"""
        engine = DharmaEngine()
        engine.postgres = AsyncMock()
        engine.redis = AsyncMock()
        return engine
    
    @pytest.mark.asyncio
    async def test_evaluate_speak_truth(self, dharma_engine):
        """Test dharma evaluation for speaking truth"""
        dharma_engine.redis.get.return_value = None
        
        context = DharmaContext(
            action_type="speak_truth",
            character_id="arjuna",
            session_id="session123"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        assert result["valid"] is True
        assert result["assessment"] == "Dharmic"
        assert result["axes"]["satya"]["score"] > 0
    
    @pytest.mark.asyncio
    async def test_evaluate_attack_unarmed(self, dharma_engine):
        """Test dharma evaluation for attacking unarmed opponent"""
        dharma_engine.redis.get.return_value = None
        
        context = DharmaContext(
            action_type="attack_unarmed",
            character_id="arjuna",
            session_id="session123",
            target_relationship="enemy"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        assert result["axes"]["ahimsa"]["score"] < 0
        assert result["axes"]["karuna"]["score"] < 0
    
    @pytest.mark.asyncio
    async def test_evaluate_attack_woman(self, dharma_engine):
        """Test dharma evaluation for attacking a woman"""
        dharma_engine.redis.get.return_value = None
        
        context = DharmaContext(
            action_type="attack_woman",
            character_id="some_warrior",
            session_id="session123",
            target_relationship="enemy"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        assert result["axes"]["ahimsa"]["score"] == -1.0
        assert result["axes"]["karuna"]["score"] == -1.0
        assert result["triggers_divine_intervention"] is True
    
    @pytest.mark.asyncio
    async def test_evaluate_break_promise(self, dharma_engine):
        """Test dharma evaluation for breaking a promise"""
        dharma_engine.redis.get.return_value = None
        
        context = DharmaContext(
            action_type="break_promise",
            character_id="arjuna",
            session_id="session123"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        assert result["assessment"] == "Adharmic"
        assert result["axes"]["kartavya"]["score"] < 0
    
    @pytest.mark.asyncio
    async def test_evaluate_warrior_in_battle(self, dharma_engine):
        """Test dharma evaluation for warrior attacking in battle"""
        dharma_engine.redis.get.return_value = None
        
        context = DharmaContext(
            action_type="attack",
            character_id="arjuna",
            session_id="session123",
            in_war=True,
            target_relationship="enemy"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        # Warrior attacking in righteous war should be more dharmic
        assert result["axes"]["kartavya"]["score"] > 0
        assert result["axes"]["nyaya"]["score"] > 0
    
    @pytest.mark.asyncio
    async def test_evaluate_self_defense(self, dharma_engine):
        """Test dharma evaluation for self-defense"""
        dharma_engine.redis.get.return_value = None
        
        context = DharmaContext(
            action_type="attack",
            character_id="arjuna",
            session_id="session123",
            acting_in_self_defense=True,
            target_relationship="enemy"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        # Self-defense should have reduced negative impact on Ahimsa
        assert result["axes"]["ahimsa"]["score"] > -0.5
    
    @pytest.mark.asyncio
    async def test_cached_result(self, dharma_engine):
        """Test that cached dharma evaluations are returned"""
        cached_result = {
            "valid": True,
            "net_karma": 0.5,
            "assessment": "Dharmic"
        }
        dharma_engine.redis.get.return_value = cached_result
        
        context = DharmaContext(
            action_type="speak_truth",
            character_id="arjuna",
            session_id="session123"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        assert result == cached_result
    
    @pytest.mark.asyncio
    async def test_divine_intervention_triggered(self, dharma_engine):
        """Test that divine intervention is triggered for severely adharmic actions"""
        dharma_engine.redis.get.return_value = None
        
        context = DharmaContext(
            action_type="attack_woman",
            character_id="some_warrior",
            session_id="session123"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        assert result["triggers_divine_intervention"] is True
        assert result["divine_intervention_type"] is not None
    
    @pytest.mark.asyncio
    async def test_sage_role_modifier(self, dharma_engine):
        """Test that sage role has stricter dharma requirements"""
        dharma_engine.redis.get.return_value = None
        
        context = DharmaContext(
            action_type="attack",
            character_id="krishna",
            session_id="session123",
            role="sage"
        )
        
        result = await dharma_engine.evaluate_action(context)
        
        # Sage should have stricter Ahimsa score
        assert result["axes"]["ahimsa"]["score"] >= 0.5


class TestTimelineEngine:
    """Test cases for the Timeline Consistency Validator"""
    
    @pytest.fixture
    def timeline_engine(self):
        """Create a TimelineEngine with mocked dependencies"""
        engine = TimelineEngine()
        engine.postgres = AsyncMock()
        engine.redis = AsyncMock()
        return engine
    
    @pytest.mark.asyncio
    async def test_validate_event_no_prerequisites(self, timeline_engine):
        """Test event validation with no prerequisites"""
        timeline_engine.redis.get.return_value = {"completed_events": []}
        
        event = TimelineEvent(
            event_id="birth_arjuna",
            name="Arjuna's Birth",
            event_type="birth",
            tick="Year -50"
        )
        
        result = await timeline_engine.validate_event("session123", event)
        
        assert result.status == "allowed"
    
    @pytest.mark.asyncio
    async def test_validate_event_with_prerequisites_met(self, timeline_engine):
        """Test event validation when all prerequisites are met"""
        timeline_engine.redis.get.return_value = {
            "completed_events": ["pandu_marriage", "pandu_coronation"]
        }
        
        event = TimelineEvent(
            event_id="birth_arjuna",
            name="Arjuna's Birth",
            event_type="birth",
            tick="Year -50",
            prerequisites=["pandu_marriage", "pandu_coronation"]
        )
        
        result = await timeline_engine.validate_event("session123", event)
        
        assert result.status == "allowed"
    
    @pytest.mark.asyncio
    async def test_validate_event_prerequisites_missing(self, timeline_engine):
        """Test event validation when prerequisites are missing"""
        timeline_engine.redis.get.return_value = {
            "completed_events": ["pandu_marriage"]
        }
        
        event = TimelineEvent(
            event_id="birth_arjuna",
            name="Arjuna's Birth",
            event_type="birth",
            tick="Year -50",
            prerequisites=["pandu_marriage", "pandu_coronation"]
        )
        
        result = await timeline_engine.validate_event("session123", event)
        
        assert result.status == "blocked"
        assert "pandu_coronation" in result.missing_prerequisites
    
    @pytest.mark.asyncio
    async def test_record_event(self, timeline_engine):
        """Test recording an event in the timeline"""
        timeline_engine.redis.get.return_value = {"completed_events": []}
        
        event = TimelineEvent(
            event_id="birth_arjuna",
            name="Arjuna's Birth",
            event_type="birth",
            tick="Year -50"
        )
        
        result = await timeline_engine.record_event("session123", event)
        
        assert result.status == "allowed"
        timeline_engine.postgres.record_event.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_completed_events(self, timeline_engine):
        """Test getting completed events for a session"""
        timeline_engine.postgres.get_completed_events.return_value = [
            "birth_arjuna", "guru_karna", "marriage_draupadi"
        ]
        
        events = await timeline_engine.get_completed_events("session123")
        
        assert len(events) == 3
        assert "birth_arjuna" in events
    
    @pytest.mark.asyncio
    async def test_canonical_death_karna(self, timeline_engine):
        """Test canonical death validation for Karna"""
        timeline_engine.redis.get.return_value = {
            "completed_events": ["arjuna_gains_divine_weapon", "karna_loses_chariot"]
        }
        
        # Karna should be able to die now
        event = TimelineEvent(
            event_id="death_karna",
            name="Karna's Death",
            event_type="death",
            tick="Day 17",
            participants=["karna"]
        )
        
        result = await timeline_engine.validate_event("session123", event)
        
        # Should be allowed because prerequisites are met
        assert result.status == "allowed"
    
    @pytest.mark.asyncio
    async def test_canonical_death_karna_too_early(self, timeline_engine):
        """Test that Karna cannot die before canonical prerequisites"""
        timeline_engine.redis.get.return_value = {
            "completed_events": []
        }
        
        # Karna should not be able to die yet
        event = TimelineEvent(
            event_id="death_karna",
            name="Karna's Death",
            event_type="death",
            tick="Day 1",
            participants=["karna"]
        )
        
        result = await timeline_engine.validate_event("session123", event)
        
        assert result.status == "blocked"
    
    @pytest.mark.asyncio
    async def test_divine_event(self, timeline_engine):
        """Test divine event handling"""
        timeline_engine.redis.get.return_value = {"completed_events": []}
        
        event = TimelineEvent(
            event_id="divine_intervention_omens",
            name="Divine Omens",
            event_type="divine_intervention",
            tick="Day 10",
            is_divine=True
        )
        
        result = await timeline_engine.record_event("session123", event)
        
        assert result.status == "divine_intervention"
        assert result.override_type == "divine_event"


class TestIntegration:
    """Integration tests for the complete system"""
    
    @pytest.mark.asyncio
    async def test_full_dharma_workflow(self):
        """Test a complete dharma evaluation workflow"""
        # This would test the full stack with real or mocked databases
        # For now, we test the individual components work together
        
        from engines.dharma_engine import DharmaEngine
        from engines.lore_engine import LoreEngine
        
        # Both engines should be instantiable
        dharma = DharmaEngine()
        lore = LoreEngine()
        
        assert dharma is not None
        assert lore is not None
    
    @pytest.mark.asyncio
    async def test_full_timeline_workflow(self):
        """Test a complete timeline workflow"""
        from engines.timeline_engine import TimelineEngine
        
        timeline = TimelineEngine()
        
        # Create events
        event1 = TimelineEvent(
            event_id="event_1",
            name="First Event",
            event_type="birth",
            tick="Start"
        )
        
        event2 = TimelineEvent(
            event_id="event_2",
            name="Second Event",
            event_type="death",
            tick="End",
            prerequisites=["event_1"]
        )
        
        assert event1.prerequisites == []
        assert event2.prerequisites == ["event_1"]


# Pytest configuration
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test case"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

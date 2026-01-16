/**
 * Mythology Gaming API - JavaScript SDK Models
 * Type definitions and model classes for the SDK
 */

/**
 * Character response from the API
 */
export class CharacterResponse {
    constructor(data = {}) {
        this.id = data.id || '';
        this.name = data.name || '';
        this.known_as = data.known_as || [];
        this.parents = data.parents || [];
        this.children = data.children || [];
        this.traits = data.traits || {};
        this.boons = data.boons || [];
        this.curses = data.curses || [];
        this.constraints = data.constraints || {};
        this.can_wield = data.can_wield || [];
        this.cannot_wield = data.cannot_wield || [];
        this.relationships = data.relationships || {};
        this.species = data.species || null;
        this.origin_text = data.origin_text || null;
    }
}

/**
 * Dharma evaluation request context
 */
export class DharmaContext {
    constructor(options = {}) {
        this.sessionId = options.sessionId || '';
        this.characterId = options.characterId || '';
        this.actionType = options.actionType || '';
        this.targetRelationship = options.targetRelationship || 'enemy';
        this.actorRole = options.actorRole || 'warrior';
        this.actorAge = options.actorAge || 'adult';
        this.inWar = options.inWar || false;
        this.inExile = options.inExile || false;
        this.underVow = options.underVow || false;
        this.promiseMade = options.promiseMade || false;
        this.actorKnowsTruth = options.actorKnowsTruth !== false;
        this.isSelfDefense = options.isSelfDefense || false;
    }
}

/**
 * Dharma evaluation response
 */
export class DharmaEvaluationResponse {
    constructor(data = {}) {
        this.valid = data.valid || false;
        this.characterId = data.character_id || '';
        this.actionType = data.action_type || '';
        this.satya = new AxisScore(data.satya || {});
        this.kartavya = new AxisScore(data.kartavya || {});
        this.karuna = new AxisScore(data.karuna || {});
        this.ahimsa = new AxisScore(data.ahimsa || {});
        this.nyaya = new AxisScore(data.nyaya || {});
        this.netKarma = data.net_karma || 0;
        this.assessment = data.assessment || '';
        this.triggersDivineIntervention = data.triggers_divine_intervention || false;
        this.divineInterventionType = data.divine_intervention_type || null;
        this.futureConsequences = data.future_consequences || [];
        this.recommendedNarrative = data.recommended_narrative || '';
        this.loreReferences = data.lore_references || [];
    }
    
    /**
     * Check if the action is dharmic
     */
    isDharmic() {
        return this.assessment === 'Dharmic';
    }
    
    /**
     * Check if the action triggers divine intervention
     */
    hasDivineIntervention() {
        return this.triggersDivineIntervention;
    }
    
    /**
     * Get the most violated axis
     */
    getMostViolatedAxis() {
        const axes = [
            { name: 'satya', score: this.satya.score },
            { name: 'kartavya', score: this.kartavya.score },
            { name: 'karuna', score: this.karuna.score },
            { name: 'ahimsa', score: this.ahimsa.score },
            { name: 'nyaya', score: this.nyaya.score }
        ];
        
        return axes.reduce((min, axis) => 
            axis.score < min.score ? axis : min
        , axes[0]);
    }
}

/**
 * Axis score for dharma evaluation
 */
export class AxisScore {
    constructor(data = {}) {
        this.axis = data.axis || '';
        this.score = data.score || 0;
        this.weight = data.weight || 1;
        this.assessment = data.assessment || '';
    }
    
    /**
     * Check if this axis is upheld
     */
    isUpheld() {
        return this.assessment === 'Upholds';
    }
    
    /**
     * Check if this axis is violated
     */
    isViolated() {
        return this.assessment === 'Violates';
    }
}

/**
 * Timeline event request
 */
export class TimelineEventRequest {
    constructor(options = {}) {
        this.sessionId = options.sessionId || '';
        this.eventId = options.eventId || '';
        this.eventName = options.eventName || '';
        this.eventType = options.eventType || '';
        this.tick = options.tick || '';
        this.participants = options.participants || [];
        this.metadata = options.metadata || {};
    }
}

/**
 * Timeline validation response
 */
export class TimelineValidationResponse {
    constructor(data = {}) {
        this.status = data.status || '';
        this.eventId = data.event_id || '';
        this.reason = data.reason || null;
        this.missingPrerequisites = data.missing_prerequisites || [];
        this.overrideType = data.override_type || null;
        this.narrativeGuidance = data.narrative_guidance || null;
    }
    
    /**
     * Check if the event is allowed
     */
    isAllowed() {
        return this.status === 'allowed';
    }
    
    /**
     * Check if the event is blocked
     */
    isBlocked() {
        return this.status === 'blocked';
    }
    
    /**
     * Check if divine intervention is triggered
     */
    hasDivineIntervention() {
        return this.status === 'divine_intervention';
    }
}

/**
 * Session response
 */
export class SessionResponse {
    constructor(data = {}) {
        this.sessionId = data.session_id || '';
        this.userId = data.user_id || '';
        this.timelineId = data.timeline_id || '';
        this.currentTick = data.current_tick || '';
        this.createdAt = data.created_at ? new Date(data.created_at) : new Date();
    }
}

/**
 * Weapon compatibility response
 */
export class WeaponCompatibilityResponse {
    constructor(data = {}) {
        this.valid = data.valid || false;
        this.characterId = data.character_id || '';
        this.weaponId = data.weapon_id || '';
        this.canWield = data.can_wield || false;
        this.restricted = data.restricted || false;
        this.reason = data.reason || null;
        this.prerequisite = data.prerequisite || null;
    }
    
    /**
     * Check if character can wield the weapon
     */
    canWield() {
        return this.valid && this.canWield && !this.restricted;
    }
}

/**
 * Family tree response
 */
export class FamilyTree {
    constructor(data = {}) {
        this.text = data.text || '';
        this.generations = data.generations || {};
        this.characters = data.characters || [];
    }
}

/**
 * Error response from the API
 */
export class APIError extends Error {
    constructor(message, detail = null, code = 'UNKNOWN_ERROR') {
        super(message);
        this.name = 'APIError';
        this.detail = detail;
        this.code = code;
    }
}

// Export all models
export {
    CharacterResponse,
    DharmaContext,
    DharmaEvaluationResponse,
    AxisScore,
    TimelineEventRequest,
    TimelineValidationResponse,
    SessionResponse,
    WeaponCompatibilityResponse,
    FamilyTree,
    APIError
};

/**
 * Mythology Gaming API - JavaScript SDK
 * For use with web, mobile, and Node.js applications
 */

import axios from 'axios';

export class MythologyClient {
    /**
     * Create a new Mythology API client
     * @param {string} baseUrl - Base URL of the API server
     * @param {string} apiKey - Optional API key for authentication
     */
    constructor(baseUrl = 'http://localhost:8000', apiKey = null) {
        this.baseUrl = baseUrl.replace(/\/$/, '');
        this.apiKey = apiKey;
        
        this.client = axios.create({
            baseURL: `${this.baseUrl}/api/v1`,
            headers: {
                'Content-Type': 'application/json',
                ...(apiKey && { 'Authorization': `Bearer ${apiKey}` })
            }
        });
    }
    
    // Character Lore Methods
    
    /**
     * Get character data by ID
     * @param {string} characterId 
     * @returns {Promise<Object>}
     */
    async getCharacter(characterId) {
        const response = await this.client.get(`/lore/character/${characterId}`);
        return response.data;
    }
    
    /**
     * Get character relationships
     * @param {string} characterId 
     * @param {string} relationshipType - Optional filter
     * @returns {Promise<Object>}
     */
    async getRelationships(characterId, relationshipType = null) {
        let url = `/lore/character/${characterId}/relationships`;
        if (relationshipType) {
            url += `?relationship_type=${relationshipType}`;
        }
        const response = await this.client.get(url);
        return response.data;
    }
    
    /**
     * Get character lineage (ancestors and descendants)
     * @param {string} characterId 
     * @returns {Promise<Object>}
     */
    async getLineage(characterId) {
        const response = await this.client.get(`/lore/character/${characterId}/lineage`);
        return response.data;
    }
    
    /**
     * Check if a character can wield a weapon
     * @param {string} characterId 
     * @param {string} weaponId 
     * @returns {Promise<Object>}
     */
    async checkWeaponCompatibility(characterId, weaponId) {
        const response = await this.client.post('/lore/weapon/compatibility', {
            character_id: characterId,
            weapon_id: weaponId
        });
        return response.data;
    }
    
    // Dharma Methods
    
    /**
     * Evaluate an action against dharmic principles
     * @param {Object} context - Dharma evaluation context
     * @returns {Promise<Object>}
     */
    async evaluateDharma(context) {
        const response = await this.client.post('/dharma/evaluate', {
            session_id: context.sessionId,
            character_id: context.characterId,
            action_type: context.actionType,
            target_relationship: context.targetRelationship || 'enemy',
            actor_role: context.actorRole || 'warrior',
            actor_age: context.actorAge || 'adult',
            in_war: context.inWar || false,
            in_exile: context.inExile || false,
            under_vow: context.underVow || false,
            promise_made: context.promiseMade || false,
            actor_knows_truth: context.actorKnowsTruth !== false,
            is_self_defense: context.isSelfDefense || false
        });
        return response.data;
    }
    
    /**
     * Log a dharma action result
     * @param {Object} logData - Action log data
     * @returns {Promise<Object>}
     */
    async logDharmaAction(logData) {
        const response = await this.client.post('/dharma/log', {
            session_id: logData.sessionId,
            character_id: logData.characterId,
            action_type: logData.actionType,
            axis_scores: logData.axisScores,
            net_karma: logData.netKarma,
            context: logData.context,
            is_divine_intervention: logData.isDivineIntervention || false,
            notes: logData.notes
        });
        return response.data;
    }
    
    /**
     * Get current karma for a character
     * @param {string} sessionId 
     * @param {string} characterId 
     * @returns {Promise<number>}
     */
    async getCharacterKarma(sessionId, characterId) {
        const response = await this.client.get(`/dharma/karma/${sessionId}/${characterId}`);
        return response.data.karma;
    }
    
    // Timeline Methods
    
    /**
     * Validate if an event can occur
     * @param {Object} eventData - Event data
     * @returns {Promise<Object>}
     */
    async validateTimelineEvent(eventData) {
        const response = await this.client.post('/timeline/validate', {
            session_id: eventData.sessionId,
            event_id: eventData.eventId,
            event_name: eventData.eventName,
            event_type: eventData.eventType,
            tick: eventData.tick,
            participants: eventData.participants || [],
            metadata: eventData.metadata || {}
        });
        return response.data;
    }
    
    /**
     * Record a timeline event (validates and commits)
     * @param {Object} eventData - Event data
     * @returns {Promise<Object>}
     */
    async recordTimelineEvent(eventData) {
        const response = await this.client.post('/timeline/event', {
            session_id: eventData.sessionId,
            event_id: eventData.eventId,
            event_name: eventData.eventName,
            event_type: eventData.eventType,
            tick: eventData.tick,
            participants: eventData.participants || [],
            metadata: eventData.metadata || {}
        });
        return response.data;
    }
    
    /**
     * Get completed events for a session
     * @param {string} sessionId 
     * @returns {Promise<string[]>}
     */
    async getCompletedEvents(sessionId) {
        const response = await this.client.get(`/timeline/events/${sessionId}`);
        return response.data.completed_events;
    }
    
    /**
     * Get current timeline tick for a session
     * @param {string} sessionId 
     * @returns {Promise<string>}
     */
    async getSessionTick(sessionId) {
        const response = await this.client.get(`/timeline/tick/${sessionId}`);
        return response.data.current_tick;
    }
    
    /**
     * Update the current timeline tick for a session
     * @param {string} sessionId 
     * @param {string} tick 
     * @returns {Promise<Object>}
     */
    async updateSessionTick(sessionId, tick) {
        const response = await this.client.put(`/timeline/tick/${sessionId}/${tick}`);
        return response.data;
    }
    
    // Session Methods
    
    /**
     * Create a new game session
     * @param {string} userId 
     * @param {string} timelineId - Optional timeline variant
     * @returns {Promise<Object>}
     */
    async createSession(userId, timelineId = 'default') {
        const response = await this.client.post('/session', {
            user_id: userId,
            timeline_id: timelineId
        });
        return response.data;
    }
    
    // Mythology Data Methods
    
    /**
     * Get Mahabharata family tree
     * @returns {Promise<Object>}
     */
    async getMahabharataFamily() {
        const response = await this.client.get('/mythology/mahabharata/family');
        return response.data;
    }
    
    /**
     * Get Ramayana family tree
     * @returns {Promise<Object>}
     */
    async getRamayanaFamily() {
        const response = await this.client.get('/mythology/ramayana/family');
        return response.data;
    }
    
    // Health Check
    
    /**
     * Check API health status
     * @returns {Promise<Object>}
     */
    async healthCheck() {
        const response = await this.client.get('/health');
        return response.data;
    }
}

// Export for different environments
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { MythologyClient };
} else if (typeof window !== 'undefined') {
    window.MythologyClient = MythologyClient;
}

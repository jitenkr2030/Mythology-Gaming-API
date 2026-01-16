# JavaScript/TypeScript SDK for Mythology Gaming API

This SDK provides JavaScript and TypeScript integration with the Mythology Gaming API for use in web applications, Node.js backends, and mobile apps (React Native, etc.).

## Installation

### npm/yarn

```bash
# Using npm
npm install mythology-gaming-api

# Using yarn
yarn add mythology-gaming-api
```

### CDN (Browser)

```html
<script src="https://unpkg.com/mythology-gaming-api/dist/mythology-api.min.js"></script>
<script>
    const client = new MythologyAPI.MythologyClient('http://localhost:8000');
</script>
```

### React Native

```bash
npm install mythology-gaming-api
# or
yarn add mythology-gaming-api
```

## Quick Start

```javascript
import { MythologyClient } from 'mythology-gaming-api';

const client = new MythologyClient('http://localhost:8000');

// Health check
const health = await client.healthCheck();
console.log('API Status:', health.status);

// Evaluate dharmic action
const result = await client.evaluateDharma({
    sessionId: 'session123',
    characterId: 'arjuna',
    actionType: 'attack',
    inWar: true
});

console.log('Assessment:', result.assessment);
console.log('Net Karma:', result.netKarma);
```

## Features

### Character Lore

```javascript
// Get character data
const character = await client.getCharacter('karna');
console.log('Character:', character.name);
console.log('Known as:', character.known_as);
console.log('Traits:', character.traits);

// Check weapon compatibility
const compatibility = await client.checkWeaponCompatibility('arjuna', 'gandiva');
if (compatibility.canWield) {
    console.log('Arjuna can wield Gandiva!');
}

// Get lineage
const lineage = await client.getLineage('arjuna');
console.log('Ancestors:', lineage.ancestors.length);
console.log('Descendants:', lineage.descendants.length);
```

### Dharma Evaluation

```javascript
// Evaluate simple action
const result = await client.evaluateDharma({
    sessionId: 'session123',
    characterId: 'arjuna',
    actionType: 'attack_unarmed',
    targetRelationship: 'enemy',
    actorRole: 'warrior',
    inWar: true
});

// Check individual axes
console.log('Satya:', result.satya.assessment, result.satya.score);
console.log('Ahimsa:', result.ahimsa.assessment, result.ahimsa.score);
console.log('Net Karma:', result.netKarma);

// Divine intervention check
if (result.triggersDivineIntervention) {
    console.log('Divine Intervention:', result.divineInterventionType);
    console.log('Narrative:', result.recommendedNarrative);
}

// Log the action
await client.logDharmaAction({
    sessionId: 'session123',
    characterId: 'arjuna',
    actionType: 'attack_unarmed',
    axisScores: {
        satya: result.satya.score,
        kartavya: result.kartavya.score,
        karuna: result.karuna.score,
        ahimsa: result.ahimsa.score,
        nyaya: result.nyaya.score
    },
    netKarma: result.netKarma
});
```

### Timeline Management

```javascript
// Validate timeline event
const validation = await client.validateTimelineEvent({
    sessionId: 'session123',
    eventId: 'death_karna',
    eventName: "Karna's Death",
    eventType: 'death',
    tick: 'Day 17',
    participants: ['karna', 'arjuna']
});

if (validation.isAllowed()) {
    console.log('Event can proceed!');
} else if (validation.isBlocked()) {
    console.log('Event blocked:', validation.reason);
    console.log('Missing:', validation.missingPrerequisites);
}

// Record the event
const recordResult = await client.recordTimelineEvent({
    sessionId: 'session123',
    eventId: 'death_karna',
    eventName: "Karna's Death",
    eventType: 'death',
    tick: 'Day 17',
    participants: ['karna', 'arjuna']
});

// Get completed events
const events = await client.getCompletedEvents('session123');
console.log('Completed events:', events.length);

// Update timeline tick
await client.updateSessionTick('session123', 'Day 18');
```

### Session Management

```javascript
// Create new session
const session = await client.createSession('user123', 'mahabharata');
console.log('Session:', session.sessionId);
console.log('Timeline:', session.timelineId);

// Get current karma
const karma = await client.getCharacterKarma('session123', 'arjuna');
console.log('Arjuna karma:', karma);
```

## TypeScript Support

The SDK includes full TypeScript definitions:

```typescript
import { MythologyClient, DharmaContext, TimelineEventRequest } from 'mythology-gaming-api';

const client = new MythologyClient('http://localhost:8000');

const context: DharmaContext = {
    sessionId: 'session123',
    characterId: 'arjuna',
    actionType: 'attack',
    targetRelationship: 'enemy',
    actorRole: 'warrior',
    inWar: true,
    inExile: false,
    underVow: false,
    promiseMade: false,
    actorKnowsTruth: true,
    isSelfDefense: false
};

const result = await client.evaluateDharma(context);

// Type-safe axis access
console.log('Satya score:', result.satya.score);
console.log('Assessment:', result.assessment);
```

## React Integration

```jsx
import React, { useState, useEffect } from 'react';
import { MythologyClient } from 'mythology-gaming-api';

function CharacterPanel({ characterId }) {
    const [character, setCharacter] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const client = new MythologyClient('http://localhost:8000');

    useEffect(() => {
        async function loadCharacter() {
            try {
                const data = await client.getCharacter(characterId);
                setCharacter(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }
        loadCharacter();
    }, [characterId]);

    if (loading) return <div>Loading...</div>;
    if (error) return <div>Error: {error}</div>;
    
    return (
        <div>
            <h2>{character.name}</h2>
            <p>Known as: {character.known_as.join(', ')}</p>
        </div>
    );
}
```

## Node.js Backend

```javascript
const { MythologyClient } = require('mythology-gaming-api');

// For Node.js, you might want to configure axios
const client = new MythologyClient('http://localhost:8000');

// Use in API route
app.get('/api/character/:id', async (req, res) => {
    try {
        const character = await client.getCharacter(req.params.id);
        res.json(character);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

app.post('/api/dharma/evaluate', async (req, res) => {
    try {
        const result = await client.evaluateDharma(req.body);
        res.json(result);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});
```

## Error Handling

```javascript
import { APIError } from 'mythology-gaming-api';

try {
    const result = await client.getCharacter('unknown');
} catch (error) {
    if (error instanceof APIError) {
        console.error('API Error:', error.message);
        console.error('Code:', error.code);
        console.error('Detail:', error.detail);
    } else {
        console.error('Unknown error:', error);
    }
}
```

## Configuration

### Custom Axios Instance

```javascript
import axios from 'axios';
import { MythologyClient } from 'mythology-gaming-api';

const axiosInstance = axios.create({
    timeout: 10000,
    headers: {
        'Custom-Header': 'value'
    }
});

const client = new MythologyClient('http://localhost:8000', null, axiosInstance);
```

### Authentication

```javascript
// Bearer Token
const client = new MythologyClient('http://localhost:8000', 'your-api-key');
```

## Requirements

- Node.js 16+ or modern browser
- axios 0.21+ (peer dependency)
- TypeScript 4.5+ (for type definitions)

## Supported Environments

- Node.js 16+
- Modern browsers (Chrome, Firefox, Safari, Edge)
- React Native 0.70+
- Next.js (Client and Server components)
- Deno (with some configuration)

## Performance Tips

1. **Connection Pooling**: Axios maintains connection pooling by default
2. **Caching**: Cache character data locally for frequently accessed characters
3. **Batching**: No built-in batching; make parallel requests as needed
4. **WebSockets**: For real-time updates, implement WebSocket connection separately

## Troubleshooting

### Network Errors

```javascript
try {
    const result = await client.healthCheck();
} catch (error) {
    if (error.code === 'ECONNREFUSED') {
        console.error('Cannot connect to API server');
    } else if (error.code === 'ETIMEDOUT') {
        console.error('Request timed out');
    }
}
```

### CORS Errors (Browser)

If you encounter CORS errors in the browser:

1. Configure the API server to allow your origin
2. Or use a proxy server

```javascript
// Using a proxy
const client = new MythologyClient('/api/proxy');
```

### TypeScript Import Issues

If you have issues with imports:

```typescript
// Try different import styles
import * as MythologyAPI from 'mythology-gaming-api';
// or
import { MythologyClient } from 'mythology-gaming-api';
// or
const MythologyAPI = require('mythology-gaming-api');
```

## License

MIT License - See the main repository for details.

## Support

- Documentation: https://docs.mythology-api.com/javascript
- Issues: https://github.com/your-org/mythology-gaming-api/issues
- npm: https://www.npmjs.com/package/mythology-gaming-api

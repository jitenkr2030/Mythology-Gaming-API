# Mythology Gaming API
FastAPI-based backend for managing Indian mythology-based game content

## Project Overview

The Mythology Gaming API provides a canonical truth engine for Indian mythology-based games and interactive experiences. It consists of three core engines:

1. **Character Lore Engine** - Manages character data, relationships, boons, curses, and power constraints using Neo4j graph database
2. **Dharma Decision Tree Engine** - Evaluates player actions against the five axes of dharmic ethics (Satya, Kartavya, Karuna, Ahimsa, Nyaya)
3. **Timeline Consistency Validator** - Ensures events occur in canonically valid order using PostgreSQL event sourcing

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Git

### Running with Docker

```bash
# Clone the repository
git clone https://github.com/your-org/mythology-gaming-api.git
cd mythology-gaming-api

# Start all services
docker-compose up -d

# Check API health
curl http://localhost:8000/health

# View API documentation
open http://localhost:8000/docs
```

### Running Locally

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: .\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Start dependencies (Neo4j, PostgreSQL, Redis)
docker-compose up -d neo4j postgres redis

# Run the API
python -m uvicorn src.main:app --reload
```

## API Endpoints

### Character Lore
- `GET /api/v1/lore/character/{id}` - Get character data
- `GET /api/v1/lore/character/{id}/relationships` - Get relationships
- `GET /api/v1/lore/character/{id}/lineage` - Get lineage
- `POST /api/v1/lore/weapon/compatibility` - Check weapon compatibility

### Dharma Decision Tree
- `POST /api/v1/dharma/evaluate` - Evaluate action
- `POST /api/v1/dharma/log` - Log action result
- `GET /api/v1/dharma/karma/{session}/{character}` - Get karma

### Timeline Validation
- `POST /api/v1/timeline/validate` - Validate event
- `POST /api/v1/timeline/event` - Record event
- `GET /api/v1/timeline/events/{session}` - Get completed events
- `PUT /api/v1/timeline/tick/{session}/{tick}` - Update tick

## SDKs

### Unity (C#)

```csharp
using Mythology.Gaming.API;

var client = new MythologyClient("http://localhost:8000");

// Evaluate a dharmic action
var result = await client.EvaluateDharmaAsync(new DharmaContext
{
    SessionId = "session123",
    CharacterId = "arjuna",
    ActionType = "attack",
    InWar = true
});
```

### Unreal Engine (C++)

```cpp
#include "MythologyAPISubsystem.h"

UMythologyAPISubsystem* API = UMythologyAPIFunctionLibrary::GetMythologyAPISubsystem(this);
API->EvaluateDharma(Context, FMythologyDharmaDelegate::CreateUObject(this, &MyClass::OnDharmaEvaluated));
```

### JavaScript/TypeScript

```javascript
import { MythologyClient } from 'mythology-gaming-api';

const client = new MythologyClient('http://localhost:8000');

const result = await client.evaluateDharma({
    sessionId: 'session123',
    characterId: 'arjuna',
    actionType: 'attack',
    inWar: true
});
```

## Configuration

Environment variables (prefix: `MGA_`):

| Variable | Description | Default |
|----------|-------------|---------|
| `NEO4J__URI` | Neo4j connection URI | bolt://localhost:7687 |
| `NEO4J__USER` | Neo4j username | neo4j |
| `NEO4J__PASSWORD` | Neo4j password | mythology123 |
| `POSTGRES__HOST` | PostgreSQL host | localhost |
| `POSTGRES__PORT` | PostgreSQL port | 5432 |
| `POSTGRES__DATABASE` | Database name | mythology_gaming |
| `REDIS__HOST` | Redis host | localhost |
| `REDIS__PORT` | Redis port | 6379 |
| `API__PORT` | API port | 8000 |
| `API__DEBUG` | Debug mode | false |

## Project Structure

```
mythology-gaming-api/
├── config/
│   ├── settings.py           # Configuration management
│   └── logging_config.py     # Logging setup
├── src/
│   ├── main.py               # FastAPI application entry point
│   ├── api/
│   │   ├── routes.py         # REST API endpoints
│   │   └── grpc_server.py    # gRPC service definitions
│   ├── models/
│   │   ├── domain.py         # Domain models
│   │   └── schemas.py        # Pydantic schemas
│   ├── engines/
│   │   ├── lore_engine.py    # Character Lore Engine
│   │   ├── dharma_engine.py  # Dharma Decision Tree Engine
│   │   └── timeline_engine.py # Timeline Consistency Validator
│   ├── services/
│   │   └── game_state.py     # Game state management
│   └── database/
│       ├── neo4j_conn.py     # Neo4j connection manager
│       ├── postgres_conn.py  # PostgreSQL connection manager
│       └── redis_conn.py     # Redis connection manager
├── sdks/
│   ├── unity/                # Unity C# SDK
│   ├── unreal/               # Unreal C++ SDK
│   └── javascript/           # JavaScript/TypeScript SDK
├── tests/
│   ├── test_lore_engine.py
│   ├── test_dharma_engine.py
│   └── test_timeline_engine.py
├── scripts/
│   └── seed_data.py          # Database seeding script
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Development

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test
pytest tests/test_dharma_engine.py -v
```

### Seeding Database

```bash
# Seed with sample mythology data
python scripts/seed_data.py
```

### Code Style

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

## Architecture

### Character Lore Engine (Neo4j)

The Character Lore Engine uses a graph database to model the complex relationships in Indian mythology:

- **Nodes**: Characters, Weapons (Astras), Places, Events
- **Relationships**: Family ties, guru-shishya, alliances, boons, curses
- **Query Patterns**: Lineage traversal, relationship filtering, constraint checking

### Dharma Decision Tree Engine (Python)

The Dharma Engine evaluates actions against five core ethical axes:

1. **Satya (Truth)** - Honesty and truthfulness
2. **Kartavya (Duty)** - Fulfilling role obligations
3. **Karuna (Compassion)** - Mercy and empathy
4. **Ahimsa (Non-violence)** - Avoiding harm
5. **Nyaya (Justice)** - Fairness and appropriate retribution

Each axis is scored from -1.0 (violates) to +1.0 (upholds), with role and context modifiers applied.

### Timeline Consistency Validator (PostgreSQL)

The Timeline Engine uses event sourcing to ensure narrative consistency:

- **Event Log**: Immutable record of all events
- **Dependency Graph**: Prerequisites between events
- **Knowledge Tracking**: What characters know at each point
- **Death Validation**: Enforce canonical death conditions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - See LICENSE file for details.

## Support

- Documentation: https://docs.mythology-api.com
- Issues: https://github.com/your-org/mythology-gaming-api/issues
- Discord: https://discord.gg/mythology-api

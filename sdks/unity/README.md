# Unity SDK for Mythology Gaming API

This SDK provides Unity/C# integration with the Mythology Gaming API.

## Installation

### Option 1: Unity Package Manager (Recommended)

1. Download the `MythologyClient.cs` file
2. In Unity, go to `Assets > Import New Asset`
3. Select the `MythologyClient.cs` file
4. The SDK will be available under `Assets > Mythology > API`

### Option 2: Copy Source

Copy the contents of this directory into your Unity project's `Assets` folder.

## Quick Start

```csharp
using Mythology.Gaming.API;

// Create client
var client = new MythologyClient("http://localhost:8000");

// Evaluate a dharmic action
var result = await client.EvaluateDharmaAsync(new DharmaContext
{
    SessionId = "session123",
    CharacterId = "arjuna",
    ActionType = "attack",
    TargetRelationship = "enemy",
    ActorRole = "warrior",
    InWar = true
});

// Check if action is dharmic
if (result.valid)
{
    Debug.Log($"Action is {result.assessment}");
    Debug.Log($"Net Karma: {result.net_karma}");
}
```

## Features

### Character Lore

```csharp
// Get character data
var character = await client.GetCharacterAsync("karna");
Debug.Log($"Character: {character.name}");
Debug.Log($"Traits: {string.Join(", ", character.traits.Keys)}");

// Check weapon compatibility
var compatibility = await client.CheckWeaponCompatibilityAsync("arjuna", "brahmastra");
if (compatibility.canWield)
{
    Debug.Log("Arjuna can wield the Brahmastra!");
}
```

### Dharma Evaluation

```csharp
// Evaluate complex dharma context
var dharmaContext = new DharmaContext
{
    SessionId = sessionId,
    CharacterId = "arjuna",
    ActionType = "attack_unarmed",
    TargetRelationship = "enemy",
    ActorRole = "warrior",
    InWar = true
};

var result = await client.EvaluateDharmaAsync(dharmaContext);

// Check individual axes
Debug.Log($"Satya: {result.satya.score} ({result.satya.assessment})");
Debug.Log($"Ahimsa: {result.ahimsa.score} ({result.ahimsa.assessment})");
Debug.Log($"Net Karma: {result.net_karma}");

// Check for divine intervention
if (result.triggersDivineIntervention)
{
    Debug.LogWarning($"Divine intervention: {result.divineInterventionType}");
}
```

### Timeline Validation

```csharp
// Validate timeline event
var timelineEvent = new TimelineEventRequest
{
    SessionId = sessionId,
    EventId = "death_karna",
    EventName = "Karna's Death",
    EventType = "death",
    Tick = "Day 17",
    Participants = new List<string> { "karna", "arjuna" }
};

var validation = await client.RecordTimelineEventAsync(timelineEvent);

if (validation.status == "allowed")
{
    Debug.Log("Event recorded successfully!");
}
else if (validation.status == "blocked")
{
    Debug.LogError($"Event blocked: {validation.reason}");
    foreach (var missing in validation.missingPrerequisites)
    {
        Debug.Log($"Missing: {missing}");
    }
}
```

## Requirements

- Unity 2021.3 or later
- .NET Standard 2.1 / C# 8.0
- Newtonsoft.Json (included in newer Unity versions)

## Supported Platforms

- Windows (Editor & Build)
- macOS (Editor & Build)
- Linux (Editor & Build)
- iOS (requires IL2CPP)
- Android (requires ARM64)
- WebGL (requires Unity 2021.3+)

## Error Handling

```csharp
try
{
    var result = await client.GetCharacterAsync("invalid_character");
}
catch (MythologyAPIException ex)
{
    Debug.LogError($"API Error ({ex.StatusCode}): {ex.Message}");
}
```

## Performance Tips

1. **Cache Character Data**: Use `GetCharacterAsync` once and cache the result
2. **Batch Validations**: For multiple timeline events, validate before recording
3. **Use Web Requests Wisely**: Avoid calling the API every frame; use event-driven patterns

## Advanced Usage

### Creating a Session

```csharp
var session = await client.CreateSessionAsync(
    userId: "player123",
    timelineId: "mahabharata"
);

Debug.Log($"Session created: {session.sessionId}");
```

### Tracking Karma Over Time

```csharp
// Get current karma
float karma = await client.GetCharacterKarmaAsync(sessionId, "arjuna");
Debug.Log($"Current karma: {karma}");

// Log actions
await client.LogDharmaActionAsync(new DharmaActionLog
{
    SessionId = sessionId,
    CharacterId = "arjuna",
    ActionType = "attack",
    AxisScores = new Dictionary<string, float>
    {
        { "satya", 0.5f },
        { "kartavya", 0.8f },
        { "karuna", -0.3f },
        { "ahimsa", -0.2f },
        { "nyaya", 0.6f }
    },
    NetKarma = 0.28f
});
```

## Troubleshooting

### Connection Errors

- Verify the API server is running
- Check CORS settings on the API
- Ensure no firewall is blocking requests

### JSON Parsing Errors

- Make sure you're using the latest SDK version
- Check that character/event IDs are correct
- Verify your Unity JSON settings

## License

MIT License - See the main repository for details.

## Support

- Documentation: https://docs.mythology-api.com/unity
- Issues: https://github.com/your-org/mythology-gaming-api/issues

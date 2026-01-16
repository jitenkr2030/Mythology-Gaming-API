# Unreal Engine SDK for Mythology Gaming API

This SDK provides Unreal Engine (C++) integration with the Mythology Gaming API.

## Installation

### Prerequisites

- Unreal Engine 5.0 or later
- Visual Studio 2019+ (Windows) or Xcode (macOS)
- C++17 support enabled

### Setup Steps

1. **Add to Your Project**

   Copy the contents of the `unreal/` directory into your project's `Source/{ProjectName}/` folder:

   ```
   Source/MyGame/
   ├── MyGame.h
   ├── MyGame.cpp
   ├── MythologyAPI/         # <-- Copy here
   │   ├── MythologyAPISubsystem.h
   │   ├── MythologyAPISubsystem.cpp
   │   └── MythologyAPITypes.h
   ```

2. **Update Build.cs**

   Add the module to your project's build configuration:

   ```csharp
   // MyGame.Build.cs
   PublicDependencyModuleNames.AddRange(new string[] {
       "Core",
       "CoreUObject",
       "Engine",
       "InputCore",
       "MythologyAPI"  // Add this
   });
   ```

3. **Rebuild Project**

   ```bash
   # Generate project files
   ./GenerateProjectFiles.bat

   # Build
   ./MyGame.sln
   ```

## Quick Start

### Initialization

```cpp
#include "MythologyAPISubsystem.h"

void AMyGameMode::BeginPlay()
{
    Super::BeginPlay();
    
    // Get the subsystem
    UMythologyAPISubsystem* MythologyAPI = GetWorld()->GetGameInstance()->GetSubsystem<UMythologyAPISubsystem>();
    
    if (MythologyAPI)
    {
        // Configure the API
        MythologyAPI->Configure(TEXT("http://localhost:8000"));
        
        // Check health
        MythologyAPI->HealthCheck(FMythologyHealthCheckDelegate::CreateUObject(this, &AMyGameMode::OnHealthChecked));
    }
}

void AMyGameMode::OnHealthChecked(const FMythologyHealthResponse& Response)
{
    if (Response.Status == TEXT("healthy"))
    {
        UE_LOG(LogTemp, Log, TEXT("Mythology API is ready!"));
    }
}
```

### Character Lore

```cpp
void AMyCharacter::GetKarnaInfo()
{
    UMythologyAPISubsystem* MythologyAPI = GetWorld()->GetGameInstance()->GetSubsystem<UMythologyAPISubsystem>();
    
    if (MythologyAPI)
    {
        MythologyAPI->GetCharacter(
            TEXT("karna"),
            FMythologyCharacterDelegate::CreateUObject(this, &AMyCharacter::OnCharacterReceived)
        );
    }
}

void AMyCharacter::OnCharacterReceived(const FMythologyCharacterResponse& Character)
{
    UE_LOG(LogTemp, Log, TEXT("Character: %s"), *Character.Name);
    UE_LOG(LogTemp, Log, TEXT("Generosity: %f"), Character.Traits[TEXT("generosity")]);
}
```

### Dharma Evaluation

```cpp
void AMyCharacter::EvaluateAttackAction()
{
    UMythologyAPISubsystem* MythologyAPI = GetWorld()->GetGameInstance()->GetSubsystem<UMythologyAPISubsystem>();
    
    if (MythologyAPI)
    {
        // Create dharma context
        FDharmaContext Context;
        Context.SessionId = CurrentSessionId;
        Context.CharacterId = TEXT("arjuna");
        Context.ActionType = TEXT("attack");
        Context.TargetRelationship = TEXT("enemy");
        Context.ActorRole = TEXT("warrior");
        Context.bInWar = true;
        
        MythologyAPI->EvaluateDharma(
            Context,
            FMythologyDharmaDelegate::CreateUObject(this, &AMyCharacter::OnDharmaEvaluated)
        );
    }
}

void AMyCharacter::OnDharmaEvaluated(const FMythologyDharmaResponse& Response)
{
    UE_LOG(LogTemp, Log, TEXT("Dharmic Assessment: %s"), *Response.Assessment);
    UE_LOG(LogTemp, Log, TEXT("Net Karma: %f"), Response.NetKarma);
    
    if (Response.TriggersDivineIntervention)
    {
        UE_LOG(LogTemp, Warning, TEXT("Divine intervention: %s"), *Response.DivineInterventionType);
    }
}
```

### Timeline Validation

```cpp
void AMyGameMode::RecordDeathEvent()
{
    UMythologyAPISubsystem* MythologyAPI = GetWorld()->GetGameInstance()->GetSubsystem<UMythologyAPISubsystem>();
    
    if (MythologyAPI)
    {
        FTimelineEventRequest Event;
        Event.SessionId = CurrentSessionId;
        Event.EventId = TEXT("death_karna");
        Event.EventName = TEXT("Karna's Death");
        Event.EventType = TEXT("death");
        Event.Tick = TEXT("Day 17");
        Event.Participants = { TEXT("karna"), TEXT("arjuna") };
        
        MythologyAPI->RecordTimelineEvent(
            Event,
            FMythologyTimelineDelegate::CreateUObject(this, &AMyGameMode::OnTimelineEventRecorded)
        );
    }
}

void AMyGameMode::OnTimelineEventRecorded(const FMythologyTimelineResponse& Response)
{
    if (Response.Status == TEXT("allowed"))
    {
        UE_LOG(LogTemp, Log, TEXT("Event recorded successfully"));
    }
    else if (Response.Status == TEXT("blocked"))
    {
        UE_LOG(LogTemp, Warning, TEXT("Event blocked: %s"), *Response.Reason);
        for (const FString& Missing : Response.MissingPrerequisites)
        {
            UE_LOG(LogTemp, Warning, TEXT("Missing: %s"), *Missing);
        }
    }
}
```

## Blueprint Support

All SDK methods are exposed to Blueprints. You can use them directly from the editor:

1. Get the Game Instance subsystem
2. Call any API method
3. Handle the async callback

### Blueprint Example

```
1. Get Game Instance
2. Get MythologyAPISubsystem
3. Call "Evaluate Dharma" with context
4. On success -> Print assessment
```

## Available Methods

### Health
- `HealthCheck(Delegate)`

### Lore
- `GetCharacter(Id, Delegate)`
- `GetCharacterRelationships(Id, Type, Delegate)`
- `GetCharacterLineage(Id, Delegate)`
- `CheckWeaponCompatibility(Character, Weapon, Delegate)`

### Dharma
- `EvaluateDharma(Context, Delegate)`
- `LogDharmaAction(Log, Delegate)`
- `GetCharacterKarma(Session, Character, Delegate)`

### Timeline
- `ValidateTimelineEvent(Event, Delegate)`
- `RecordTimelineEvent(Event, Delegate)`
- `GetCompletedEvents(Session, Delegate)`
- `GetSessionTick(Session, Delegate)`
- `UpdateSessionTick(Session, Tick, Delegate)`

### Session
- `CreateSession(UserId, TimelineId, Delegate)`

### Mythology Data
- `GetMahabharataFamily(Delegate)`
- `GetRamayanaFamily(Delegate)`

## Type Definitions

All types are defined in `MythologyAPITypes.h`:

```cpp
// Response types (BlueprintType)
USTRUCT(BlueprintType)
struct FMythologyCharacterResponse { ... }

USTRUCT(BlueprintType)
struct FMythologyDharmaResponse { ... }

USTRUCT(BlueprintType)
struct FMythologyTimelineResponse { ... }

// Request types
USTRUCT(BlueprintType)
struct FDharmaContext { ... }

USTRUCT(BlueprintType)
struct FTimelineEventRequest { ... }
```

## Async Patterns

The SDK uses Unreal's delegate system for async operations:

### Lambda Callbacks (C++20)

```cpp
MythologyAPI->GetCharacter(TEXT("karna"), 
    [this](const FMythologyCharacterResponse& Response) {
        UE_LOG(LogTemp, Log, TEXT("Got character: %s"), *Response.Name);
    });
```

### Member Function Delegates

```cpp
MythologyAPI->GetCharacter(TEXT("karna"), 
    FMythologyCharacterDelegate::CreateUObject(this, &MyClass::OnCharacterReceived));
```

### Blueprint Delegates

Events dispatched to Blueprint graphs automatically.

## Error Handling

```cpp
void AMyClass::OnDharmaError(const FMythologyGenericResponse& Error)
{
    UE_LOG(LogTemp, Error, TEXT("API Error: %s - %s"), 
        *Error.Status, *Error.Message);
}
```

## Performance Considerations

1. **HTTP Requests**: Async by default, won't block the game thread
2. **Caching**: Implement caching in your game code for frequently accessed data
3. **Batching**: No built-in batching; make multiple async calls as needed
4. **Memory**: Response structs are small and stack-allocated

## Troubleshooting

### Module Not Found

Ensure the module is added to your Build.cs:
```csharp
PublicDependencyModuleNames.AddRange(new string[] { "MythologyAPI" });
```

### Delegate Not Firing

- Check that the owning object is still valid
- Verify the API server is running
- Check network connectivity

### Compilation Errors

- Ensure C++17 is enabled in your project
- Update to Unreal Engine 5.0 or later
- Check that all header files are included

## Platform Support

| Platform | Support Level |
|----------|--------------|
| Windows | Full |
| macOS | Full |
| Linux | Full |
| iOS | Full (requires network permissions) |
| Android | Full (requires network permissions) |
| Consoles | Limited (contact for details) |

## License

MIT License - See the main repository for details.

## Support

- Documentation: https://docs.mythology-api.com/unreal
- Issues: https://github.com/your-org/mythology-gaming-api/issues

// Copyright 2024 Mythology Gaming API
// Unreal Engine SDK Types Header

#pragma once

#include "CoreMinimal.h"
#include "MythologyAPITypes.generated.h"

// Delegate declarations for async callbacks

DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyHealthCheckDelegate, const FMythologyHealthResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyCharacterDelegate, const FMythologyCharacterResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyRelationshipsDelegate, const FMythologyRelationshipsResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyLineageDelegate, const FMythologyLineageResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyWeaponCompatDelegate, const FMythologyWeaponCompatResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyDharmaDelegate, const FMythologyDharmaResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyGenericDelegate, const FMythologyGenericResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyKarmaDelegate, float, Karma);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyTimelineDelegate, const FMythologyTimelineResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyEventsDelegate, const TArray<FString>&, Events);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyTickDelegate, FString, Tick);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologySessionDelegate, const FMythologySessionResponse&, Response);
DECLARE_DYNAMIC_DELEGATE_OneParam(FMythologyFamilyDelegate, const FMythologyFamilyResponse&, Response);

// Response structures

USTRUCT(BlueprintType)
struct FMythologyHealthResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Status;
    
    UPROPERTY(BlueprintReadOnly)
    FString Version;
    
    UPROPERTY(BlueprintReadOnly)
    TMap<FString, FString> Components;
};

USTRUCT(BlueprintType)
struct FMythologyCharacterResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Id;
    
    UPROPERTY(BlueprintReadOnly)
    FString Name;
    
    UPROPERTY(BlueprintReadOnly)
    TArray<FString> KnownAs;
    
    UPROPERTY(BlueprintReadOnly)
    TMap<FString, float> Traits;
    
    UPROPERTY(BlueprintReadOnly)
    TArray<FString> Boons;
    
    UPROPERTY(BlueprintReadOnly)
    TArray<FString> Curses;
    
    UPROPERTY(BlueprintReadOnly)
    bool bCannotAttackUnarmed;
    
    UPROPERTY(BlueprintReadOnly)
    bool bCannotRefuseAlms;
};

USTRUCT(BlueprintType)
struct FMythologyCharacterRelationship
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Type;
    
    UPROPERTY(BlueprintReadOnly)
    FString TargetId;
    
    UPROPERTY(BlueprintReadOnly)
    FString TargetName;
};

USTRUCT(BlueprintType)
struct FMythologyRelationshipsResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString CharacterId;
    
    UPROPERTY(BlueprintReadOnly)
    TMap<FString, TArray<FMythologyCharacterRelationship>> Relationships;
};

USTRUCT(BlueprintType)
struct FMythologyAncestor
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Id;
    
    UPROPERTY(BlueprintReadOnly)
    FString Name;
    
    UPROPERTY(BlueprintReadOnly)
    int32 Generation;
};

USTRUCT(BlueprintType)
struct FMythologyLineageResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString CharacterId;
    
    UPROPERTY(BlueprintReadOnly)
    TArray<FMythologyAncestor> Ancestors;
    
    UPROPERTY(BlueprintReadOnly)
    TArray<FMythologyAncestor> Descendants;
};

USTRUCT(BlueprintType)
struct FMythologyWeaponCompatResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    bool bValid;
    
    UPROPERTY(BlueprintReadOnly)
    FString CharacterId;
    
    UPROPERTY(BlueprintReadOnly)
    FString WeaponId;
    
    UPROPERTY(BlueprintReadOnly)
    bool bCanWield;
    
    UPROPERTY(BlueprintReadOnly)
    bool bRestricted;
    
    UPROPERTY(BlueprintReadOnly)
    FString Reason;
    
    UPROPERTY(BlueprintReadOnly)
    FString PrerequisiteId;
    
    UPROPERTY(BlueprintReadOnly)
    FString PrerequisiteName;
};

// Dharma Types

USTRUCT(BlueprintType)
struct FDharmaContext
{
    GENERATED_BODY()
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString SessionId;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString CharacterId;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString ActionType;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString TargetRelationship;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString ActorRole;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    bool bInWar;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    bool bInExile;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    bool bUnderVow;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    bool bPromiseMade;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    bool bActorKnowsTruth;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    bool bIsSelfDefense;
};

USTRUCT(BlueprintType)
struct FAxisScore
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Axis;
    
    UPROPERTY(BlueprintReadOnly)
    float Score;
    
    UPROPERTY(BlueprintReadOnly)
    FString Assessment;
};

USTRUCT(BlueprintType)
struct FMythologyDharmaResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    bool bValid;
    
    UPROPERTY(BlueprintReadOnly)
    FString CharacterId;
    
    UPROPERTY(BlueprintReadOnly)
    FString ActionType;
    
    UPROPERTY(BlueprintReadOnly)
    FAxisScore Satya;
    
    UPROPERTY(BlueprintReadOnly)
    FAxisScore Kartavya;
    
    UPROPERTY(BlueprintReadOnly)
    FAxisScore Karuna;
    
    UPROPERTY(BlueprintReadOnly)
    FAxisScore Ahimsa;
    
    UPROPERTY(BlueprintReadOnly)
    FAxisScore Nyaya;
    
    UPROPERTY(BlueprintReadOnly)
    float NetKarma;
    
    UPROPERTY(BlueprintReadOnly)
    FString Assessment;
    
    UPROPERTY(BlueprintReadOnly)
    bool bTriggersDivineIntervention;
    
    UPROPERTY(BlueprintReadOnly)
    FString DivineInterventionType;
    
    UPROPERTY(BlueprintReadOnly)
    FString RecommendedNarrative;
};

USTRUCT(BlueprintType)
struct FDharmaActionLog
{
    GENERATED_BODY()
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString SessionId;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString CharacterId;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString ActionType;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    float NetKarma;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    bool bIsDivineIntervention;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString Notes;
};

USTRUCT(BlueprintType)
struct FMythologyGenericResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Status;
    
    UPROPERTY(BlueprintReadOnly)
    FString Message;
};

// Timeline Types

USTRUCT(BlueprintType)
struct FTimelineEventRequest
{
    GENERATED_BODY()
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString SessionId;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString EventId;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString EventName;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString EventType;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FString Tick;
    
    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    TArray<FString> Participants;
};

USTRUCT(BlueprintType)
struct FMythologyTimelineResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Status;
    
    UPROPERTY(BlueprintReadOnly)
    FString EventId;
    
    UPROPERTY(BlueprintReadOnly)
    FString Reason;
    
    UPROPERTY(BlueprintReadOnly)
    TArray<FString> MissingPrerequisites;
    
    UPROPERTY(BlueprintReadOnly)
    FString OverrideType;
    
    UPROPERTY(BlueprintReadOnly)
    FString NarrativeGuidance;
};

USTRUCT(BlueprintType)
struct FMythologySessionResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString SessionId;
    
    UPROPERTY(BlueprintReadOnly)
    FString UserId;
    
    UPROPERTY(BlueprintReadOnly)
    FString TimelineId;
    
    UPROPERTY(BlueprintReadOnly)
    FString CurrentTick;
    
    UPROPERTY(BlueprintReadOnly)
    FDateTime CreatedAt;
};

USTRUCT(BlueprintType)
struct FMythologyFamilyMember
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Id;
    
    UPROPERTY(BlueprintReadOnly)
    FString Name;
    
    UPROPERTY(BlueprintReadOnly)
    FString Species;
};

USTRUCT(BlueprintType)
struct FMythologyFamilyResponse
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadOnly)
    FString Text;
    
    UPROPERTY(BlueprintReadOnly)
    TArray<FMythologyFamilyMember> Characters;
};

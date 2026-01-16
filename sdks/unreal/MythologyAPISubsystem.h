// Copyright 2024 Mythology Gaming API
// Unreal Engine SDK Header

#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "MythologyAPITypes.h"
#include "MythologyAPISubsystem.generated.h"

/**
 * Mythology Gaming API Subsystem for Unreal Engine
 * Provides blueprint-accessible methods for all API endpoints
 */
UCLASS()
class MYTHOLOGYAPI_API UMythologyAPISubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()

public:
    // Begin USubsystem
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    virtual void Deinitialize() override;
    // End USubsystem

    /** API Configuration */
    void Configure(FString InBaseUrl, FString InAPIKey = TEXT(""));

    /** Health Check */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Health")
    void HealthCheck(const FMythologyHealthCheckDelegate& Delegate);

    // Character Lore Methods
    
    /** Get character by ID */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Lore")
    void GetCharacter(FString CharacterId, const FMythologyCharacterDelegate& Delegate);

    /** Get character relationships */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Lore")
    void GetCharacterRelationships(FString CharacterId, FString RelationshipType = TEXT(""), const FMythologyRelationshipsDelegate& Delegate);

    /** Get character lineage */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Lore")
    void GetCharacterLineage(FString CharacterId, const FMythologyLineageDelegate& Delegate);

    /** Check weapon compatibility */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Lore")
    void CheckWeaponCompatibility(FString CharacterId, FString WeaponId, const FMythologyWeaponCompatDelegate& Delegate);

    // Dharma Methods
    
    /** Evaluate dharmic action */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Dharma")
    void EvaluateDharma(FDharmaContext Context, const FMythologyDharmaDelegate& Delegate);

    /** Log dharma action */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Dharma")
    void LogDharmaAction(FDharmaActionLog Log, const FMythologyGenericDelegate& Delegate);

    /** Get character karma */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Dharma")
    void GetCharacterKarma(FString SessionId, FString CharacterId, const FMythologyKarmaDelegate& Delegate);

    // Timeline Methods
    
    /** Validate timeline event */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Timeline")
    void ValidateTimelineEvent(FTimelineEventRequest Event, const FMythologyTimelineDelegate& Delegate);

    /** Record timeline event */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Timeline")
    void RecordTimelineEvent(FTimelineEventRequest Event, const FMythologyTimelineDelegate& Delegate);

    /** Get completed events */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Timeline")
    void GetCompletedEvents(FString SessionId, const FMythologyEventsDelegate& Delegate);

    /** Get session tick */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Timeline")
    void GetSessionTick(FString SessionId, const FMythologyTickDelegate& Delegate);

    /** Update session tick */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Timeline")
    void UpdateSessionTick(FString SessionId, FString Tick, const FMythologyGenericDelegate& Delegate);

    // Session Methods
    
    /** Create new session */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Session")
    void CreateSession(FString UserId, FString TimelineId = TEXT("default"), const FMythologySessionDelegate& Delegate);

    // Mythology Data
    
    /** Get Mahabharata family tree */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Mythology")
    void GetMahabharataFamily(const FMythologyFamilyDelegate& Delegate);

    /** Get Ramayana family tree */
    UFUNCTION(BlueprintCallable, Category = "Mythology API|Mythology")
    void GetRamayanaFamily(const FMythologyFamilyDelegate& Delegate);

private:
    FString BaseUrl;
    FString APIKey;
    TSharedPtr<class IHttpRequest, ESPMode::ThreadSafe> CurrentRequest;

    template<typename DelegateType>
    void MakeRequest(FString Endpoint, FString Verb, TSharedPtr<FJsonObject> Body, DelegateType Delegate);

    void HandleResponse(FHttpRequestPtr Request, FHttpResponsePtr Response, bool bWasSuccessful);
    
    template<typename DelegateType>
    void OnRequestComplete(FHttpRequestPtr Request, FHttpResponsePtr Response, bool bWasSuccessful, DelegateType Delegate);
};

/**
 * Blueprint function library forMythology API
 */
UCLASS()
class MYTHOLOGYAPI_API UMythologyAPIFunctionLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()

public:
    /** Get the Mythology API subsystem */
    UFUNCTION(BlueprintCallable, Category = "Mythology API", meta = (WorldContext = "WorldContextObject"))
    static UMythologyAPISubsystem* GetMythologyAPISubsystem(const UObject* WorldContextObject);

    /** Helper to create Dharma Context */
    UFUNCTION(BlueprintPure, Category = "Mythology API|Dharma")
    static FDharmaContext MakeDharmaContext(
        FString SessionId,
        FString CharacterId,
        FString ActionType,
        FString TargetRelationship = TEXT("enemy"),
        FString ActorRole = TEXT("warrior"),
        bool bInWar = false,
        bool bInExile = false,
        bool bUnderVow = false
    );

    /** Helper to create Timeline Event Request */
    UFUNCTION(BlueprintPure, Category = "Mythology API|Timeline")
    static FTimelineEventRequest MakeTimelineEventRequest(
        FString SessionId,
        FString EventId,
        FString EventName,
        FString EventType,
        FString Tick,
        TArray<FString> Participants
    );
};

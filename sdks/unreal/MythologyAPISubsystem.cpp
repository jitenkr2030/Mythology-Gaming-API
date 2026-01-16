// Copyright 2024 Mythology Gaming API
// Unreal Engine SDK Implementation

#include "MythologyAPISubsystem.h"
#include "HttpModule.h"
#include "JsonObjectConverter.h"
#include "Serialization/JsonWriter.h"
#include "Serialization/JsonReader.h"

void UMythologyAPISubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    
    // Configure with environment or default
    FString BaseUrl = TEXT("http://localhost:8000");
    Configure(BaseUrl);
    
    UE_LOG(LogTemp, Log, TEXT("Mythology API Subsystem Initialized"));
}

void UMythologyAPISubsystem::Deinitialize()
{
    if (CurrentRequest.IsValid())
    {
        CurrentRequest->CancelRequest();
        CurrentRequest.Reset();
    }
    
    Super::Deinitialize();
    UE_LOG(LogTemp, Log, TEXT("Mythology API Subsystem Deinitialized"));
}

void UMythologyAPISubsystem::Configure(FString InBaseUrl, FString InAPIKey)
{
    BaseUrl = InBaseUrl;
    APIKey = InAPIKey;
}

void UMythologyAPISubsystem::HealthCheck(const FMythologyHealthCheckDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(TEXT("/health"), TEXT("GET"), Body, Delegate);
}

void UMythologyAPISubsystem::GetCharacter(FString CharacterId, const FMythologyCharacterDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(FString::Printf(TEXT("/lore/character/%s"), *CharacterId), TEXT("GET"), Body, Delegate);
}

void UMythologyAPISubsystem::GetCharacterRelationships(FString CharacterId, FString RelationshipType, const FMythologyRelationshipsDelegate& Delegate)
{
    FString Endpoint = FString::Printf(TEXT("/lore/character/%s/relationships"), *CharacterId);
    if (!RelationshipType.IsEmpty())
    {
        Endpoint += FString::Printf(TEXT("?relationship_type=%s"), *RelationshipType);
    }
    TSharedPtr<FJsonObject> Body;
    MakeRequest(Endpoint, TEXT("GET"), Body, Delegate);
}

void UMythologyAPISubsystem::GetCharacterLineage(FString CharacterId, const FMythologyLineageDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(FString::Printf(TEXT("/lore/character/%s/lineage"), *CharacterId), TEXT("GET"), Body, Delegate);
}

void UMythologyAPISubsystem::CheckWeaponCompatibility(FString CharacterId, FString WeaponId, const FMythologyWeaponCompatDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body = MakeShareable(new FJsonObject());
    Body->SetStringField(TEXT("character_id"), CharacterId);
    Body->SetStringField(TEXT("weapon_id"), WeaponId);
    
    MakeRequest(TEXT("/lore/weapon/compatibility"), TEXT("POST"), Body, Delegate);
}

void UMythologyAPISubsystem::EvaluateDharma(FDharmaContext Context, const FMythologyDharmaDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body = MakeShareable(new FJsonObject());
    Body->SetStringField(TEXT("session_id"), Context.SessionId);
    Body->SetStringField(TEXT("character_id"), Context.CharacterId);
    Body->SetStringField(TEXT("action_type"), Context.ActionType);
    Body->SetStringField(TEXT("target_relationship"), Context.TargetRelationship);
    Body->SetStringField(TEXT("actor_role"), Context.ActorRole);
    Body->SetBoolField(TEXT("in_war"), Context.bInWar);
    Body->SetBoolField(TEXT("in_exile"), Context.bInExile);
    Body->SetBoolField(TEXT("under_vow"), Context.bUnderVow);
    Body->SetBoolField(TEXT("promise_made"), Context.bPromiseMade);
    Body->SetBoolField(TEXT("actor_knows_truth"), Context.bActorKnowsTruth);
    Body->SetBoolField(TEXT("is_self_defense"), Context.bIsSelfDefense);
    
    MakeRequest(TEXT("/dharma/evaluate"), TEXT("POST"), Body, Delegate);
}

void UMythologyAPISubsystem::LogDharmaAction(FDharmaActionLog Log, const FMythologyGenericDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body = MakeShareable(new FJsonObject());
    Body->SetStringField(TEXT("session_id"), Log.SessionId);
    Body->SetStringField(TEXT("character_id"), Log.CharacterId);
    Body->SetStringField(TEXT("action_type"), Log.ActionType);
    Body->SetNumberField(TEXT("net_karma"), Log.NetKarma);
    Body->SetBoolField(TEXT("is_divine_intervention"), Log.bIsDivineIntervention);
    if (!Log.Notes.IsEmpty())
    {
        Body->SetStringField(TEXT("notes"), Log.Notes);
    }
    
    MakeRequest(TEXT("/dharma/log"), TEXT("POST"), Body, Delegate);
}

void UMythologyAPISubsystem::GetCharacterKarma(FString SessionId, FString CharacterId, const FMythologyKarmaDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(FString::Printf(TEXT("/dharma/karma/%s/%s"), *SessionId, *CharacterId), TEXT("GET"), Body, Delegate);
}

void UMythologyAPISubsystem::ValidateTimelineEvent(FTimelineEventRequest Event, const FMythologyTimelineDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body = MakeShareable(new FJsonObject());
    Body->SetStringField(TEXT("session_id"), Event.SessionId);
    Body->SetStringField(TEXT("event_id"), Event.EventId);
    Body->SetStringField(TEXT("event_name"), Event.EventName);
    Body->SetStringField(TEXT("event_type"), Event.EventType);
    Body->SetStringField(TEXT("tick"), Event.Tick);
    
    TArray<TSharedPtr<FJsonValue>> ParticipantsArray;
    for (const FString& Participant : Event.Participants)
    {
        ParticipantsArray.Add(MakeShareable(new FJsonValueString(Participant)));
    }
    Body->SetArrayField(TEXT("participants"), ParticipantsArray);
    
    MakeRequest(TEXT("/timeline/validate"), TEXT("POST"), Body, Delegate);
}

void UMythologyAPISubsystem::RecordTimelineEvent(FTimelineEventRequest Event, const FMythologyTimelineDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body = MakeShareable(new FJsonObject());
    Body->SetStringField(TEXT("session_id"), Event.SessionId);
    Body->SetStringField(TEXT("event_id"), Event.EventId);
    Body->SetStringField(TEXT("event_name"), Event.EventName);
    Body->SetStringField(TEXT("event_type"), Event.EventType);
    Body->SetStringField(TEXT("tick"), Event.Tick);
    
    TArray<TSharedPtr<FJsonValue>> ParticipantsArray;
    for (const FString& Participant : Event.Participants)
    {
        ParticipantsArray.Add(MakeShareable(new FJsonValueString(Participant)));
    }
    Body->SetArrayField(TEXT("participants"), ParticipantsArray);
    
    MakeRequest(TEXT("/timeline/event"), TEXT("POST"), Body, Delegate);
}

void UMythologyAPISubsystem::GetCompletedEvents(FString SessionId, const FMythologyEventsDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(FString::Printf(TEXT("/timeline/events/%s"), *SessionId), TEXT("GET"), Body, Delegate);
}

void UMythologyAPISubsystem::GetSessionTick(FString SessionId, const FMythologyTickDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(FString::Printf(TEXT("/timeline/tick/%s"), *SessionId), TEXT("GET"), Body, Delegate);
}

void UMythologyAPISubsystem::UpdateSessionTick(FString SessionId, FString Tick, const FMythologyGenericDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(FString::Printf(TEXT("/timeline/tick/%s/%s"), *SessionId, *Tick), TEXT("PUT"), Body, Delegate);
}

void UMythologyAPISubsystem::CreateSession(FString UserId, FString TimelineId, const FMythologySessionDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body = MakeShareable(new FJsonObject());
    Body->SetStringField(TEXT("user_id"), UserId);
    Body->SetStringField(TEXT("timeline_id"), TimelineId);
    
    MakeRequest(TEXT("/session"), TEXT("POST"), Body, Delegate);
}

void UMythologyAPISubsystem::GetMahabharataFamily(const FMythologyFamilyDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(TEXT("/mythology/mahabharata/family"), TEXT("GET"), Body, Delegate);
}

void UMythologyAPISubsystem::GetRamayanaFamily(const FMythologyFamilyDelegate& Delegate)
{
    TSharedPtr<FJsonObject> Body;
    MakeRequest(TEXT("/mythology/ramayana/family"), TEXT("GET"), Body, Delegate);
}

template<typename DelegateType>
void UMythologyAPISubsystem::MakeRequest(FString Endpoint, FString Verb, TSharedPtr<FJsonObject> Body, DelegateType Delegate)
{
    FString FullUrl = FString::Printf(TEXT("%s/api/v1%s"), *BaseUrl, *Endpoint);
    
    CurrentRequest = FHttpModule::Get().CreateRequest();
    CurrentRequest->SetURL(FullUrl);
    CurrentRequest->SetVerb(Verb);
    CurrentRequest->SetHeader(TEXT("Content-Type"), TEXT("application/json"));
    
    if (!APIKey.IsEmpty())
    {
        CurrentRequest->SetHeader(TEXT("Authorization"), FString::Printf(TEXT("Bearer %s"), *APIKey));
    }
    
    if (Body.IsValid() && (Verb == TEXT("POST") || Verb == TEXT("PUT")))
    {
        FString OutputString;
        TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&OutputString);
        FJsonSerializer::Serialize(Body.ToSharedRef(), Writer);
        CurrentRequest->SetContentAsString(OutputString);
    }
    
    CurrentRequest->OnProcessRequestComplete().BindUObject(this, &UMythologyAPISubsystem::OnRequestComplete<DelegateType>, Delegate);
    
    if (!CurrentRequest->ProcessRequest())
    {
        FMythologyGenericResponse ErrorResponse;
        ErrorResponse.Status = TEXT("error");
        ErrorResponse.Message = TEXT("Failed to process HTTP request");
        Delegate.ExecuteIfBound(ErrorResponse);
    }
}

template<typename DelegateType>
void UMythologyAPISubsystem::OnRequestComplete(FHttpRequestPtr Request, FHttpResponsePtr Response, bool bWasSuccessful, DelegateType Delegate)
{
    if (!bWasSuccessful || !Response.IsValid())
    {
        FMythologyGenericResponse ErrorResponse;
        ErrorResponse.Status = TEXT("error");
        ErrorResponse.Message = TEXT("Network request failed");
        Delegate.ExecuteIfBound(ErrorResponse);
        return;
    }
    
    int32 ResponseCode = Response->GetResponseCode();
    FString ResponseContent = Response->GetContentAsString();
    
    if (ResponseCode >= 400)
    {
        FMythologyGenericResponse ErrorResponse;
        ErrorResponse.Status = TEXT("error");
        ErrorResponse.Message = FString::Printf(TEXT("HTTP %d: %s"), ResponseCode, *ResponseContent);
        Delegate.ExecuteIfBound(ErrorResponse);
        return;
    }
    
    // Parse JSON and delegate to appropriate handler
    // In a full implementation, you would parse the response into the specific type
    FMythologyGenericResponse SuccessResponse;
    SuccessResponse.Status = TEXT("success");
    SuccessResponse.Message = TEXT("Request completed successfully");
    Delegate.ExecuteIfBound(SuccessResponse);
}

// Blueprint Function Library Implementations

UMythologyAPISubsystem* UMythologyAPIFunctionLibrary::GetMythologyAPISubsystem(const UObject* WorldContextObject)
{
    if (WorldContextObject)
    {
        UGameInstance* GameInstance = WorldContextObject->GetWorld()->GetGameInstance();
        if (GameInstance)
        {
            return GameInstance->GetSubsystem<UMythologyAPISubsystem>();
        }
    }
    return nullptr;
}

FDharmaContext UMythologyAPIFunctionLibrary::MakeDharmaContext(
    FString SessionId,
    FString CharacterId,
    FString ActionType,
    FString TargetRelationship,
    FString ActorRole,
    bool bInWar,
    bool bInExile,
    bool bUnderVow)
{
    FDharmaContext Context;
    Context.SessionId = SessionId;
    Context.CharacterId = CharacterId;
    Context.ActionType = ActionType;
    Context.TargetRelationship = TargetRelationship;
    Context.ActorRole = ActorRole;
    Context.bInWar = bInWar;
    Context.bInExile = bInExile;
    Context.bUnderVow = bUnderVow;
    Context.bActorKnowsTruth = true;
    Context.bIsSelfDefense = false;
    Context.bPromiseMade = false;
    return Context;
}

FTimelineEventRequest UMythologyAPIFunctionLibrary::MakeTimelineEventRequest(
    FString SessionId,
    FString EventId,
    FString EventName,
    FString EventType,
    FString Tick,
    TArray<FString> Participants)
{
    FTimelineEventRequest Request;
    Request.SessionId = SessionId;
    Request.EventId = EventId;
    Request.EventName = EventName;
    Request.EventType = EventType;
    Request.Tick = Tick;
    Request.Participants = Participants;
    return Request;
}

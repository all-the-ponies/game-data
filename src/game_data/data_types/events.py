from typing import Literal

from pydantic import BaseModel, Field
from .common_types import TranslatableString, ImageBase, GameObjectId


type EventType = Literal['siege', 'blitz', 'maze']


# -------- event archive

class EventsArchive_Helpers(BaseModel):
    stage: list[GameObjectId] = Field(default_factory = list)
    community: list[GameObjectId] = Field(default_factory = list)

class EventsArchive_Revision(BaseModel):
    revision: int
    hash: str
    path: str
    helpers: EventsArchive_Helpers = Field(default_factory = EventsArchive_Helpers)
    rewards: list[GameObjectId] = Field(default_factory = list)

class EventsArchive_Event(BaseModel):
    id: str
    name: TranslatableString
    image: ImageBase[Literal['outro']]
    type: EventType
    current_rev: int
    revisions: list[EventsArchive_Revision] = Field(default_factory = list)

class EventsArchive(BaseModel):
    revision_hash_version: int = 1
    events: dict[str, EventsArchive_Event]


# -------- event index

class EventIndex_Helpers(BaseModel):
    stage: list[GameObjectId] = Field(default_factory = list)
    community: list[GameObjectId] = Field(default_factory = list)

class EventIndex_Revision(BaseModel):
    revision: int
    path: str
    helpers: EventsArchive_Helpers = Field(default_factory = EventsArchive_Helpers)
    rewards: list[GameObjectId] = Field(default_factory = list)
    

class EventIndex_Event(BaseModel):
    id: str
    name: TranslatableString
    image: ImageBase[Literal['outro']]
    type: EventType
    current_rev: int
    revisions: list[EventsArchive_Revision] = Field(default_factory = list)

class EventIndex(BaseModel):
    revision_hash_version: int = 1
    events: dict[str, EventIndex_Event]


# -------- Siege events



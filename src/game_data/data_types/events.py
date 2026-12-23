from typing import Literal

from pydantic import BaseModel, Field

from .QuestDataTypes import QuestEvents, QuestRequirements, QuestRewards, QuestTask
from .common_types import GameObjectId, ImageBase, Location, RenamedFile, TranslatableString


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


# -------- siege events


class SiegeCurrency(BaseModel):
    name: str = ""
    iap_name: str = ""
    icon: str = ""
    icon_freemium_bar: str = ""
    leaderboard_currency: GameObjectId = ""

class SiegeMainPony(BaseModel):
    id: GameObjectId = ''
    costume: GameObjectId = ""
    base_power: int = 0

class SiegeUpgradeLevel(BaseModel):
    bonus: int = 0
    cost: int = 0
    new_costume: bool = False

class SiegeConversionMilestone(BaseModel):
    currency: int = 0
    gems: int = 0

# QTE: keep it lossless enough for calculator (hits/crit + bars for loot/capping/effects)
class SiegeQTEBar(BaseModel):
    bar_type: int = 0                 # BarType
    loot: str = ""                    # Loot (e.g. Coins, Gems, leaderboard_currency, shards, "")
    loot_count: int = 0               # LootCount
    capping_type: int = 0             # CappingType
    capping_amount: int = 0           # CappingAmount
    have_crit_zone: bool = False
    crit_width: float = 0.0
    basic_width: float = 0.0
    weight: float = 0.0
    effect_type: int = 0
    effect_value: float = 0.0
    icon_scale: float = 1.0

class SiegeQTEPreset(BaseModel):
    id: str = ""                      # preset ID
    hits: int = 0                     # ActionHitsNum
    crit_chance: float = 0.0          # ActionCritChance
    crit_multiplier: float = 0.0      # ActionCritMultiplier
    boss_speed: float = 0.0           # ActionBossSpeed (optional but cheap to keep)
    boss_pointer_forward_speed: float = 0.0
    boss_pointer_backward_speed: float = 0.0
    action_gap_min: float = 0.0
    action_gap_max: float = 0.0
    bars: list[SiegeQTEBar] = Field(default_factory=list)

class SiegePoints(BaseModel):
    min: int = 0
    max: int = 0
    average: int = 0                  # expected value using crit chance (same basis as maze)

class SiegeLeaderboardBoss(BaseModel):
    boss_id: str                              # original LeaderboardBosses[].BossId
    pony_id: GameObjectId = ""                # resolved BossPony.Pony
    cooldown_seconds: int = 0
    skip_cost: int = 0
    multiplier: int = 1
    qte: SiegeQTEPreset = Field(default_factory=SiegeQTEPreset)
    points: SiegePoints = Field(default_factory=SiegePoints)

class SiegeChangelingForm(BaseModel):
    pony_id: GameObjectId                     # resolved alt form (AltPony)
    power: int = 0                            # ChangelingUPG power (kept distinct from base)

class SiegeHelper(BaseModel):
    pony_id: GameObjectId                     # real/base pony (never the Twilight placeholder)
    power: int = 0                            # HelperPowers[i] for this slot
    changeling: SiegeChangelingForm | None = None

class SiegeBoss(BaseModel):
    # balance (arenasettings_dd Bosses[])
    boss_hp: int = 0
    minion_hp: int = 0
    minions_before_boss: int = 0
    minion_currency_reward: int = 0
    currency_cappings: list[int] = Field(default_factory=list)
    time_minutes: int = 0
    clicker_bonus: dict = Field(default_factory=dict)
    # display/identity (arenasettings Bosses[])
    qte: SiegeQTEPreset = Field(default_factory=SiegeQTEPreset)
    background_image: RenamedFile = Field(default_factory = RenamedFile)
    boss_pony_id: GameObjectId = ""
    minion_pony_ids: list[GameObjectId] = Field(default_factory=list)

class SiegeQuestRef(BaseModel):
    """Quest payload stored alongside a stage or as a non-stage quest (preserves quest IDs)."""
    id: str = ""
    title: str = ""                    # string id
    description: str = ""              # string id
    completed_description: str = ""    # string id
    requirements: QuestRequirements = Field(default_factory=QuestRequirements)
    tasks: list[QuestTask] = Field(default_factory=list)
    rewards: QuestRewards = Field(default_factory=QuestRewards)
    events: QuestEvents = Field(default_factory=QuestEvents)
    auto_start: bool = False
    global_quest: bool = False
    invisible: bool = False
    skippable: bool = False
    location: Location = 'UNKNOWN'

class SiegeStage(BaseModel):
    id: str                            # == quest id (key)
    index: int = 0
    boss_id: str = ""                  # DefeatArenaBoss SubObject
    quest: SiegeQuestRef = Field(default_factory=SiegeQuestRef)
    boss: SiegeBoss = Field(default_factory=SiegeBoss)
    helpers: list[SiegeHelper] = Field(default_factory=list)
    flags: dict[str, bool] = Field(default_factory=dict)  # is_farm, is_chest, is_invisible

class SiegeQuestOrderEntry(BaseModel):
    id: str
    is_stage: bool = False

class SiegeEvent(BaseModel):
    id: str
    revision: int = 1
    type: Literal['siege'] = 'siege'

    name: TranslatableString = Field(default_factory=dict)
    image: ImageBase[Literal['outro']] = Field(default_factory=dict)
    locales: dict[str, str] = Field(default_factory=dict) # lang -> events/locales/{lang}/{event}_R{revision}.json
    building: GameObjectId | None = None
    outro_cinematic: str | None = None

    music: str = ""
    power_icon: str = ""
    currency: SiegeCurrency = Field(default_factory=SiegeCurrency)
    main_pony: SiegeMainPony

    upgrades: dict[Literal['helm', 'armor'], list[SiegeUpgradeLevel]] = Field(default_factory=dict)
    conversion_milestones: list[SiegeConversionMilestone] = Field(default_factory=list)
    leaderboard_bosses: list[SiegeLeaderboardBoss] = Field(default_factory=list)

    stages: dict[str, SiegeStage] = Field(default_factory=dict)   # keyed by quest id
    quests: dict[str, SiegeQuestRef] = Field(default_factory=dict) # non-stage quests, keyed by quest id
    quest_order: list[SiegeQuestOrderEntry] = Field(default_factory=list)


# -------- blitz events



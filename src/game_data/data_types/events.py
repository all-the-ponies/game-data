from typing import Literal

from pydantic import BaseModel, Field

from game_data.data_types.CinematicTypes import CinematicType

from .QuestDataTypes import QuestEvents, QuestRequirements, QuestRewards, QuestTask, QuestType
from .common_types import CinematicId, GameObjectId, ImageBase, Location, RenamedFile, TranslatableString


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

class SiegeStage(BaseModel):
    id: str                            # == quest id (key)
    index: int = 0
    boss_id: str = ""                  # DefeatArenaBoss SubObject
    boss: SiegeBoss = Field(default_factory=SiegeBoss)
    helpers: list[SiegeHelper] = Field(default_factory=list)
    flags: dict[str, bool] = Field(default_factory=dict)  # is_farm, is_chest, is_invisible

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
    power_icon: RenamedFile = Field(default_factory=RenamedFile)
    currency: SiegeCurrency = Field(default_factory=SiegeCurrency)
    main_pony: SiegeMainPony

    upgrades: dict[Literal['helm', 'armor'], list[SiegeUpgradeLevel]] = Field(default_factory=dict)
    conversion_milestones: list[SiegeConversionMilestone] = Field(default_factory=list)
    leaderboard_bosses: list[SiegeLeaderboardBoss] = Field(default_factory=list)

    stages: dict[str, SiegeStage] = Field(default_factory=dict)   # keyed by quest id
    start_quest: str = '' # quick reference to first quest, each quest holds the next quest id
    quests: dict[str, QuestType] = Field(default_factory=dict) # quests, keyed by quest id
    cinematics: dict[CinematicId, CinematicType] = Field(default_factory=dict)


# -------- blitz events



class BlitzCurrency(BaseModel):
    name: str = ""                     # string id
    iap_name: str = ""
    icon: RenamedFile = Field(default_factory = RenamedFile)
    icon_freemium_bar: RenamedFile = Field(default_factory = RenamedFile)

class BlitzCurrencyDrop(BaseModel):
    min: int = 0
    max: int = 0
    chance: float = 0.0

class BlitzUpgrade(BaseModel):
    type: Literal['power', 'energy', 'cooldown']
    amount: int = 0                    # cooldown: seconds subtracted from base_cooldown
    cost: int = 0

class BlitzHelper(BaseModel):
    pony_id: GameObjectId
    power_bonus: int = 0

class BlitzHelpers(BaseModel):
    all: list[BlitzHelper] = Field(default_factory=list)     # every stage
    second: list[BlitzHelper] = Field(default_factory=list)  # only second boss stages

class BlitzBoss(BaseModel):
    pony_id: GameObjectId
    hp: int
    background_image: RenamedFile = Field(default_factory=RenamedFile)

class BlitzReward(BaseModel):
    id: GameObjectId
    amount: int = 1

class BlitzStage(BaseModel):
    index: int                         # 1 based, matches order of <Prize> in the save
    boss: Literal['first', 'second']
    quest_id: str
    hp: int                            # damage needed in this stage
    total_hp: int                      # DamageDealt in the save when this stage is finished
    reward: BlitzReward
    alt_reward: BlitzReward            # given instead if already owned

class BlitzBonusPrize(BaseModel):
    id: GameObjectId
    amount: int = 1

class BlitzBonusStages(BaseModel):
    base_hp: int = 0                   # InfiniteBlitzBaseValueBonus
    hp_step: int = 0                   # InfiniteBlitzStepValueBonus
    prizes: list[BlitzBonusPrize] = Field(default_factory=list)

class BlitzConversion(BaseModel):
    basis: Literal['unspent', 'total']  # save: Currency or TotalCurrency
    milestones: list[SiegeConversionMilestone] = Field(default_factory=list)

class BlitzCommunityPrize(BaseModel):
    id: str
    min: int = 0
    max: int = 0
    weight: int = 0

class BlitzCommunity(BaseModel):
    quest_id: str
    boss_pony_id: GameObjectId = ""
    helpers: list[BlitzHelper] = Field(default_factory=list)
    start_power: int = 0
    game_seconds: int = 0
    cooldown_seconds: int = 0
    skip_cost: int = 0
    prizes: list[BlitzCommunityPrize] = Field(default_factory=list)
    settings: dict[str, float] = Field(default_factory=dict)  # remaining GameLB* tuning values

class BlitzEvent(BaseModel):
    id: str
    revision: int = 1
    type: Literal['blitz'] = 'blitz'

    name: TranslatableString = Field(default_factory=dict)
    image: ImageBase[Literal['outro']] = Field(default_factory=dict)
    locales: dict[str, str] = Field(default_factory=dict)
    building: GameObjectId | None = None
    outro_cinematic: str | None = None

    music: str = ""
    power_icon: str = ""
    currency: BlitzCurrency = Field(default_factory=BlitzCurrency)
    currency_drops: list[BlitzCurrencyDrop] = Field(default_factory=list)  # per hit
    main_pony: GameObjectId = ""

    base_power: int = 0
    base_energy: int = 0               # max energy
    base_cooldown: int = 0             # seconds to restore 1 energy
    upgrades: list[BlitzUpgrade] = Field(default_factory=list)  # bought in order

    helpers: BlitzHelpers = Field(default_factory=BlitzHelpers)
    bosses: dict[Literal['first', 'second'], BlitzBoss] = Field(default_factory=dict)
    stages: list[BlitzStage] = Field(default_factory=list)
    bonus_stages: BlitzBonusStages | None = None
    community: BlitzCommunity | None = None
    conversion: BlitzConversion

    starting_quest: str = '' # reference to first quest
    quests: dict[str, QuestType] = Field(default_factory=dict)  # in play order
    cinematics: dict[CinematicId, CinematicType] = Field(default_factory=dict)

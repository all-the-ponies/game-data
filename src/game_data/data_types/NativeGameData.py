import json
from pathlib import Path
from typing import cast

from luna_kit.cinematictable import CinematicTable
from luna_kit.gameobjectdata import GameObjectData, ShopItem
from luna_kit.loc import LOC
from luna_kit.questtable import QuestManager, QuestTable
from luna_kit.typings import (
    ArenaQTESettingsType,
    DefaultGameCampaignType,
    FusionData,
    GroupQuestsType,
    PonyTasksType,
    PrizeTypes,
)
from luna_kit.typings.defaultGameCampaign import DefaultGameCampaignType, MazeData, FortuneShopDataType
from luna_kit.xml import parse_xml

from .common_types import Language, TranslatableString




class NativeGameData:
    game_folder: Path
    
    _game_object_data: GameObjectData | None = None
    _default_game_campaign: DefaultGameCampaignType | None = None
    locs: dict[Language, LOC]

    def __init__(self, game_folder: str | Path) -> None:
        self.game_folder = Path(game_folder)

        self.locs = {
            cast(Language, (loc := LOC(str(filename)))['DEV_ID'].lower().strip()): loc
            for filename in self.game_folder.glob('*.loc')
        }
    
    def get_content_version(self) -> str:
        return parse_xml(self.game_folder/'data_ver.xml')[0].get('Value', '')
    
    def get_game_object_data(self):
        return GameObjectData(
            self.game_folder/'gameobjectdata.xml',
            self.game_folder/'shopdata.xml',
            self.game_folder/'gameobjectcategorydata.xml',
        )

    @property
    def game_object_data(self) -> GameObjectData:
        if self._game_object_data is None:
            self._game_object_data = self.get_game_object_data()
        return self._game_object_data
    
    def get_default_game_campaign(self) -> DefaultGameCampaignType:
        with open(self.game_folder/'defaultGameCampaign.json', 'r', encoding = 'utf-8') as file:
            return json.load(file)

    @property
    def default_game_campaign(self) -> DefaultGameCampaignType:
        if self._default_game_campaign is None:
            self._default_game_campaign = self.get_default_game_campaign()
        
        return self._default_game_campaign
    
    def get_quest_manager(self):
        return QuestManager(self.game_folder/'questmanager.xml')
    
    def get_quest_table(self):
        return QuestTable(self.game_folder/'questtable.xml')
    
    def get_cinematic_table(self):
        return CinematicTable(
            self.game_folder/'cinematictable.xml',
            self.game_folder/'cinematicmanager.xml'
        )
    
    def get_fortune_shop_data(self) -> FortuneShopDataType | None:
        fortune_shop_data: FortuneShopDataType | None = None

        if (self.game_folder/'fortuneshopdata.json').exists():
            with open(self.game_folder/'fortuneshopdata.json', 'r') as file:
                fortune_shop_data = json.load(file)
        else:
            default_game_campaign = self.get_default_game_campaign()
            fortune_shop_data = default_game_campaign.get('global_defines', {}).get(
                'fortune_shop_data',
                default_game_campaign.get('global_defines', {}).get('personal_shop_data')
            )
        
        return fortune_shop_data
    

    def translate_string(self, key: str) -> TranslatableString:
        return {lang: loc.translate(key).strip().replace('|', '') for lang, loc in self.locs.items()}

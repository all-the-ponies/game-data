

import pathlib


from game_data.data_types import GameData
from game_data.data_types.NativeGameData import NativeGameData






class Events:
    def __init__(
        self,
        native_game_data: NativeGameData,
    ) -> None:
        pass

    def ingest(self):
        pass
    
    def publish(self, game_data: GameData):
        """
        Generate index and save to dist folder
        """

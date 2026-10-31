
import functools
import json
import pandas as pd

from pathlib import Path

from typing import Callable, List, Optional, Dict

from .export import ExportHelper
from ..core.states.base import State, OptionalState


class DataHandler:
    """
    Manages the rating states and controls the backbone data
    """

    _df: Optional[pd.DataFrame]
    _states: Dict[int, Dict[str, State]]
    _video_paths: Dict[int, str]
    _valid: Dict[int, bool] # all states valid

    def __init__(self, states: Dict[int, Dict[str, State]], video_paths: Dict[int, str], *, df=None):
        self._current_index: int = 0
        self._df = df
        self._states = states
        self._video_paths = video_paths
        self._valid = self._compute_validity()

        if len(states) > len(video_paths):
            raise ValueError("Can not have more states than video paths")

        self._listeners: List[Callable[[int], None]] = []
        self._state_listeners: List[Callable[[str, State], None]] = []

        self._refresh_state_listeners()

        self.export_helper = ExportHelper(self)
    
    def __len__(self):
        return len(self._video_paths)

    @property
    def current_index(self) -> int:
        """
        Getter for current index.
        """
        return self._current_index

    @current_index.setter
    def current_index(self, value: int):
        """
        Setter for current index, triggers event if changed
        """

        if value >= self.total_videos:
            raise ValueError(f"The currect video index ({value}) must be below the total amount of videos ({self.total_videos})")

        if self._current_index != value:
            self._current_index = value
            self._trigger_index_changed()
    
    def set_current_index(self, value: int):
        self.current_index = value

    @property
    def total_videos(self):
        """
        Total amount of videos in the rating
        """
        return len(self._video_paths)
    
    @property
    def current_video_path(self) -> str:
        """
        Getter for the current video path
        """
        return self._video_paths[self.current_index]

    def add_index_changed_listener(self, listener: Callable[[int], None]):
        """
        Registers a function that gets called when index changes
        """
        
        self._listeners.append(listener)

    def _trigger_index_changed(self):
        """
        Calls all registered listener functions with the new index
        """

        for listener in self._listeners:
            listener(self.current_index)
    
    def save_json(self, filename, **kwargs):
        """
        Saves the video paths and corresponding states as JSON
        """

        data = {
            'states': self._states,
            'videos': self._video_paths,
        }

        with open(filename, 'w') as f:
            json.dump(data, f, **kwargs)
        
    def export_xlsx(self, filename: Path | str):
        self.export_helper().to_excel(filename)
    
    @classmethod
    def from_json(cls, filename: Path | str):
        """
        Initializes a data handler instance with the video paths and corresponding states from the given JSON
        """
        
        with open(filename, 'r') as f:
            data = json.load(f)
        
        states = {int(index): cls.reconstruct_states(states) for index, states in data['states'].items()}
        videos = {int(index): path for index, path in data['videos'].items()}

        return cls(states, videos)
    
    @classmethod
    def from_df(cls, df: pd.DataFrame, column: str):
        """
        Initializes a data handler instance with the video paths in the selected column of the given dataframe
        """

        states = {}
        videos = df[column].to_dict()
        # TODO check whether column contains videos

        return cls(states, videos, df=df)
    
    @classmethod
    def read_csv_columns(cls, filename: Path | str, **kwargs):
        df = pd.read_csv(filename, **kwargs)

        return df.keys()
    
    @classmethod
    def from_csv(cls, filename: Path | str, column: str, **kwargs):
        """
        Initializes a data handler instance with the video paths in the selected column in a csv table
        """

        df = pd.read_csv(filename, **kwargs)
        
        return cls.from_df(df, column)
    
    @classmethod
    def read_excel_columns(cls, filename: Path | str, **kwargs):
        df = pd.read_excel(filename, **kwargs)

        return df.keys()
    
    @classmethod
    def from_excel(cls, filename: Path | str, column: str, **kwargs):
        """
        Initializes a data handler instance with the video paths in the selected column in an excel table
        """

        df = pd.read_excel(filename, **kwargs)
        
        return cls.from_df(df, column)
    
    @classmethod
    def reconstruct_states(cls, states: dict) -> State:
        """
        Reconstructs the state for each feature in the given dict (of a single recording)
        """

        return {feature: cls.reconstruct_state(feature, data) for feature, data in states.items()}

    @classmethod
    def reconstruct_state(cls, feature: str, data: dict):
        """
        Creates the corresponding state instance for the given feature with the given data
        """

        from ..widgets.rating import RATING_WIDGET_MAP

        state = RATING_WIDGET_MAP[feature].state_class()

        # HOTFIX
        if 'positions' in data:
            data['positions'] = {int(key): value for key,value in data['positions'].items()}

        state.update(data)

        # update the "present" state as stored
        if isinstance(state, OptionalState):
            state.present = data['present']

        return state
    
    def select_previous(self):
        """
        Selects the previous video
        """

        self.current_index -= 1
        
    def select_next(self):
        """
        Selects the next video
        """

        self.current_index += 1
    
    def add_state_listener(self, listener: Callable[[int, str, 'State'], None]):
        """
        Register a listener function that gets called on updates.
        """
        if callable(listener):
            self._state_listeners.append(listener)
    
    def on_state_changed(self, index: int, key: str, state: State):
        """
        Handles the notification about modifications in every observed state
        """

        # cache state validity
        self._valid[index] = len(self.get_states(index=index, valid=False)) == 0 # no invalid states

        # only propagate currently shown events
        if index != self.current_index:
            return
        
        for listener in self._state_listeners:
            listener(key, state)

    def get_or_create_state(self, key: str, state: State):
        """
        Obtain the state for `key` at the current index or register the given state instead
        """

        if not self.current_index in self._states:
            self._states[self.current_index] = {}

        if not key in self._states[self.current_index]:
            self._states[self.current_index][key] = state

            f = functools.partial(self.on_state_changed, self.current_index, key)

            state.add_listener(f)

        return self._states[self.current_index][key]
    
    def _refresh_state_listeners(self):
        """
        Hooks in the 'state changed' listerner function of this instance into every state
        """
        
        for index, states in self._states.items():
            for key, state in states.items():
                f = functools.partial(self.on_state_changed, index, key)

                state.add_listener(f)

    def get_states(self, index=None, valid=None):
        """
        Get a list containing each valid state key
        """

        if index is None:
            index = self.current_index

        filtered_states = {}
        
        for key, state in self._states[index].items():
            if valid is None or state.is_valid() == valid:
                filtered_states[key] = state
        
        return filtered_states

    def is_valid(self, index=None):
        """
        Indicates whether every rated state is valid for the given idnex
        """
        
        if index is None:
            index = self.current_index

        try:
            return self._valid[index]
        except KeyError:
            return False

    def get_indices(self, valid=None):
        """
        Indicates whether every rated state is valid for the given idnex
        """
        
        return [k for k, v in self._valid.items() if valid is None or v == valid]

    @property
    def last_valid_index(self):
        valid = self.get_indices(valid=True)

        if not len(valid):
            raise ValueError("No valid ratings yet")
        
        return max(valid)

    def _compute_validity(self):
        valid = {}

        for i in range(self.total_videos):
            try:
                invalid_states = self.get_states(index=i, valid=False)

                valid[i] = len(invalid_states)==0
            except KeyError:
                pass
        
        return valid
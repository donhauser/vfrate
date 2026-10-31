
from copy import deepcopy

from typing import List, Callable


# TODO using "traitlets" would be really nice for this
class State(dict):
    """
    Enhanced dictionary for storing the rating state for a particular recording
    """

    def __init__(self):
        self._initial = self.get_initial()
        self._listeners: List[Callable[['State'], None]] = []

        super().__init__(deepcopy(self._initial))
    
    @property
    def assessable(self) -> bool:
        """
        Indicates whether the state could be assessed/rated
        """
        return self['assessable']
    
    @assessable.setter
    def assessable(self, value: bool):
        """
        Set the assessability of the state
        """
        self['assessable'] = value
    
    def get_initial(self) -> dict:
        return {
            'assessable': True,
        }
    
    def reset(self):
        """
        Reset the state to its initial state
        """
        self.clear()
        self.update(deepcopy(self._initial))
    
    def is_valid(self):
        return self != self._initial or not self.assessable
    
    def add_listener(self, listener: Callable[['State'], None]):
        """
        Register a listener function that gets called on updates.
        """
        if callable(listener):
            self._listeners.append(listener)
    
    def _notify(self):
        """
        Notify all registered listeners of an update.
        """
        for listener in self._listeners:
            listener(self)
    
    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        self._notify()
    
    def update(self, *args, **kwargs):
        super().update(*args, **kwargs)
        self._notify()

    def clear(self):
        super().clear()
        self._notify()


class OptionalState(State):
    """
    Storage for the rating state for a particular recording which might not be present

    For non-present features, the state is swapped to the provided fallback `non_present`
    """

    def __init__(self):
        super().__init__()

        self._copy = None
        self._non_present = self.get_non_present()
    
    @property
    def present(self):
        """
        Indicates whether the feature is present
        """

        return self._copy is None
    
    @present.setter
    def present(self, value: bool):
        """
        Specify whether the feature is present
        """

        if value != self.present:
            if value:
                # restore the state
                self.clear()
                self.update(self._copy)
                self._copy = None
            else:
                # store the state and replace with the provided fallback
                self._copy = self.copy()
                self.clear()
                self.update(deepcopy(self._non_present))
    
    def get_initial(self) -> dict:
        return super().get_initial() | {
            'present': True,
        }
    
    def get_non_present(self) -> dict:
        non_present = self.get_initial()
        
        # indicate not present in the dummy state
        non_present['present'] = False 
        
        return non_present
    
    def reset(self):
        """
        Reset the state to it's initial state
        """

        self._copy = None

        super().reset()
    
    def is_valid(self):
        return super().is_valid() or not self.present
    

from .base import State, OptionalState


class ValueState(State):
    
    def get_initial(self) -> dict:
        return super().get_initial() | {
            'value': None
        }


class SingleChoiceState(State):
    
    def get_initial(self) -> dict:
        return super().get_initial() | {
            'choice': None
        }


class MultiSelectionState(State):
    
    def get_initial(self) -> dict:
        return super().get_initial() | {
            'selected': []
        }


class LeftRightInpaintState(OptionalState):
    
    def get_initial(self) -> dict:
        return super().get_initial() | {
            'left': [],
            'right': [],
        }


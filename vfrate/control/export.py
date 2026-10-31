
import pandas as pd

from ..core import DEFAULT_GLOTTAL_CLOSURE
from ..core.states import State, ValueState, SingleChoiceState, MultiSelectionState, LeftRightInpaintState
from ..core.images import get_glottis_image

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from .data import DataHandler


class ExportHelper:

    def __init__(self, data_handler: 'DataHandler'):
        self.data_handler = data_handler

        # col_{state.key}
    
    def __call__(self):
        rows = {}
        
        for i, states in self.data_handler._states.items():
            rows[i] = {}
            
            for key, state in states.items():
                if state.assessable:
                    rows[i] |= self.export(key, states)
                
                rows[i] |= {key+"_assess": state.assessable}
            
            rows[i]['video'] = self.data_handler._video_paths[i]
        
        return pd.DataFrame.from_dict(rows, orient='index')
    
    def export(self, key: str, states: dict[str, State]):
        state = states[key]

        if isinstance(state, ValueState):
            return self.export_value(key, state)
        elif isinstance(state, SingleChoiceState):
            return self.export_choice(key, state)
        elif isinstance(state, MultiSelectionState):
            return self.export_selected(key, state)
        elif isinstance(state, LeftRightInpaintState):
            return self.export_lr(key, state, states['closure']['choice'])
        
        return {f'{key}_{k}': v for k,v in state.items() if k != 'assessable'}
    
    def export_value(self, key: str, state: ValueState):
        return {key: state['value']}
    
    def export_choice(self, key: str, state: SingleChoiceState):
        return {key: state['choice']}
    
    def export_selected(self, key: str, state: MultiSelectionState, delimeter=';'):
        return {key: delimeter.join(state['selected'])}
    
    def export_lr(self, key: str, state: LeftRightInpaintState, closure: str):
        
        image = get_glottis_image(closure or DEFAULT_GLOTTAL_CLOSURE)

        right_area = image.compute_inpaint_fraction(state['right'], 'right')
        left_area = image.compute_inpaint_fraction(state['left'], 'left')

        return {
            f'{key}_left': right_area,
            f'{key}_right': left_area,
        }
    
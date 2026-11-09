
import pandas as pd

from ..core import DEFAULT_GLOTTAL_CLOSURE
from ..core.states import State, ValueState, SingleChoiceState, MultiSelectionState, LeftRightInpaintState
from ..core.images import get_glottis_image

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from .data import DataHandler


# Mapping of widgets to left/right side
VFRATE_SIDE_MAP = {
    'amplitude_left': 'L',
    'amplitude_right': 'R',
    'wave_left': 'L',
    'wave_right': 'R',
    'vibrations_left': 'L',
    'vibrations_right': 'R',
    'supraglottis_left': 'L',
    'supraglottis_right': 'R',
    'supraglottis_anterior': 'A',
    'supraglottis_posterior': 'P',
}


class ExportHelper:

    def __init__(self, data_handler: 'DataHandler'):
        self.data_handler = data_handler
    
    def __call__(self):
        """
        Exports data from states to a DataFrame.
        """
        rows = {}
        
        for i, states in self.data_handler._states.items():
            rows[i] = {}
            
            for key, state in states.items():
                if state.assessable:
                    rows[i] |= self.export(key, states)
                
                rows[i] |= {key+"_assess": state.assessable}
            
            rows[i]['video'] = self.data_handler._video_paths[i]
        
        df = pd.DataFrame.from_dict(rows, orient='index')

        return self.post(df)

    def post(self, df):
        """
        Post-process the exported rating:
         - Add 'single_organic' to indicate presence of any organic
         - Filling missing 'phase_closure' values with 100 for irregular/incomplete/spindle closures
         - Setting default values for supraglottis measurements when no choice is made
         - Flipping internal representation of vibration and supraglottis measurements
         - Converting side/region data to percentages (everything should have 0-100 range)
        """

        df['single_organic'] = df.organic.str.replace(r'.*;.*', lambda x: float('NaN'), regex=True)

        # fill missing phase_closure=100 values
        df.loc[df.closure.isin(['irregular', 'spindle', 'incomplete']), 'phase_closure'] = 100

        # no choise corresponds to default value
        df.loc[df.supraglottis_left.isnull() & df.supraglottis_assess, 'supraglottis_left'] = 1
        df.loc[df.supraglottis_right.isnull() & df.supraglottis_assess, 'supraglottis_right'] = 1
        df.loc[df.supraglottis_anterior.isnull() & df.supraglottis_assess, 'supraglottis_anterior'] = 1
        df.loc[df.supraglottis_posterior.isnull() & df.supraglottis_assess, 'supraglottis_posterior'] = 1

        # flip internal representation
        for key in ['vibrations_left', 'vibrations_right', 'supraglottis_left', 'supraglottis_right', 'supraglottis_anterior', 'supraglottis_posterior']:
            df[key] = 1 - df[key]

        # convert side/region data to percentage
        for col in VFRATE_SIDE_MAP.keys():
            df[col] *= 100

        return df
    
    def export(self, key: str, states: dict[str, State]):
        """
        Export state data based on its type.
        """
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
        """
        Export a ValueState's value.
        """
        return {key: state['value']}
    
    def export_choice(self, key: str, state: SingleChoiceState):
        """
        Export a SingleChoiceState's choice.
        """
        return {key: state['choice']}
    
    def export_selected(self, key: str, state: MultiSelectionState, delimeter=';'):
        """
        Export a MultiSelectionState's selected items as a delimited string.
        """
        return {key: delimeter.join(state['selected'])}
    
    def export_lr(self, key: str, state: LeftRightInpaintState, closure: str):
        """
        Export LeftRightInpaintState data with computed areas from the glottal closure image.
        """
        image = get_glottis_image(closure or DEFAULT_GLOTTAL_CLOSURE)

        right_area = image.compute_inpaint_fraction(state['right'], 'right')
        left_area = image.compute_inpaint_fraction(state['left'], 'left')

        return {
            f'{key}_left': right_area,
            f'{key}_right': left_area,
        }
    
from PySide6.QtWidgets import QWidget, QCheckBox, QLayout, QGridLayout

from collections.abc import Iterable

from .base import BaseSelectionWidget
from ..grid import BaseGridMixin
from .... import core


class BaseCheckboxWidget(BaseGridMixin, BaseSelectionWidget):
    """
    Base widget for listing options as checkboxes (nominal rating)
    """
    
    # Checkboxes for different widget options
    checkboxes : dict[str, QCheckBox]
    
    state_class = core.states.MultiSelectionState
    state: core.states.MultiSelectionState

    def __init__(self, parent=None):
        self.checkboxes = {}

        super().__init__(parent)
    
    def generate_labels(self) -> Iterable[tuple[QCheckBox]]:
        """
        Uses the nominal keys to generate an image and text label for QT
        """
        
        for key, text in self.names.items():

            self.checkboxes[key] = checkbox = QCheckBox(text)

            self.add_events(checkbox, key)

            yield (checkbox, )
    
    def add_events(self, checkbox, key):
        """
        Links required events for checkbox interaction
        """

        checkbox.stateChanged.connect(lambda x: self.on_select(key, x))
    
    def create_grid(self, labels : Iterable[tuple[QCheckBox]]) -> QLayout:
        """
        Creates a vertical grid of the given image and text labels
        """
        
        grid = QWidget()
        grid_layout = QGridLayout()

        for i, (label, ) in enumerate(labels):
            grid_layout.addWidget(label, i, 0)
        
        grid.setLayout(grid_layout)

        return grid
    
    def on_select(self, key : str, state : bool):
        """
        Handles changes in the state of the checkbox with the given key
        """

        self.state['selected'] = [key for key, box in self.checkboxes.items() if box.isChecked()]
        
        self.repaint()
    
    def refresh_checkboxes(self):
        """
        Adapt the checkboxes' enabled state to the current selection 
        """

        for key, box in self.checkboxes.items():
            box.blockSignals(True)
            box.setChecked(key in self.state['selected'])
            box.blockSignals(False)

    def repaint(self):
        """
        Repaints/updates the widget

        The checkboxes' enabled state is adapted to the current selection 
        """

        self.refresh_checkboxes()
        
        super().repaint()


class OrganicSelectionWidget(BaseCheckboxWidget):
    """
    Base widget for listing organic anomalies as checkboxes (nominal rating)
    """

    names = {
        'none': 'None',
        'polyp': 'Polyp',
        'cyste': 'Cyste',
        'reinke_edema': 'Reinke Edema',
        'atrophy': 'Atrophy',
        'paresis': 'Paresis',
        'nodules': 'Nodules',
        'inflamation': 'Inflamation',
        'others': 'Others'
    }

    title = "Organic Anomalies"
    description = "Abnormalities on the vocal folds"

    def refresh_checkboxes(self):
        """
        Adapt the checkboxes' enabled state to the current selection 
        """

        for key, box in self.checkboxes.items():
            if key != 'none':
                box.setDisabled('none' in set(self.state['selected']))
            else:
                box.setDisabled(len(set(self.state['selected']) - {'none'}) > 0)
        
        super().refresh_checkboxes()
    
    def create_grid(self, labels : Iterable[tuple[QCheckBox]]) -> QLayout:
        """
        Creates a vertical grid of the given image and text labels
        """
        
        grid = QWidget()
        grid_layout = QGridLayout()

        for i, (label, ) in enumerate(labels):
            grid_layout.addWidget(label, i//2, i%2)
        
        grid.setLayout(grid_layout)

        return grid
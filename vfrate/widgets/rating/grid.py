
from PySide6.QtWidgets import QWidget, QLabel, QLayout, QGridLayout

from collections.abc import Iterable


class BaseGridMixin:
    """
    Base widget for selectable options (nominal rating)
    """
    
    # grid layout orientation
    orientation = 'horizontal'
    
    def generate_labels(self) -> Iterable[tuple[QWidget]]:
        """
        Uses the nominal keys to generate labels
        """
        
        raise NotImplementedError()

    def create_grid_layout(self, labels : Iterable[Iterable[QLabel]]) -> QLayout:
        """
        Creates a grid layout containing  the given labels
        """

        layout = QGridLayout()

        for n, group in enumerate(labels):
            for i, label in enumerate(group):
                x,y = self.compute_grid_position(n, i, len(group))

                layout.addWidget(label, y, x)
        
        layout.setContentsMargins(0,0,0,0)

        return layout
    
    def create_grid(self, labels : Iterable[Iterable[QLabel]]) -> QLayout:
        """
        Creates a grid of the given labels
        """

        grid = QWidget()
        grid.setLayout(self.create_grid_layout(labels))

        return grid

    def compute_grid_position(self, n, i, group_size):
        """
        Compute the grid position of the i-th label in the n-th group
        """

        match self.orientation:
            case 'horizontal':
                return n, i
            case 'vertical':
                return i, n
            case 'vstack':
                return 0, n*group_size + i
            case 'hstack':
                return n*group_size + i, 0
        
        raise ValueError(f"Unknown orientation {self.orientation}")
    
    def initialize(self, layout : QLayout):
        """
        Initializes the widget with the given grid layout 
        """
        
        super().initialize(layout)

        self.grid = self.create_grid(self.generate_labels())
        
        layout.addWidget(self.grid)
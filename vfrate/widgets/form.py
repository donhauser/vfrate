
from PySide6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QSpacerItem, QSizePolicy, QScrollArea, QTabWidget, QFrame
from PySide6.QtCore import Qt

from . import rating
from ..control import DataHandler

class BaseRatingForm:

    # Mapping of identification keys to widgets 
    rating_widgets : dict[str, rating.BaseRatingWidget]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.rating_widgets = {k:cls() for k,cls in rating.RATING_WIDGET_MAP.items()}
    
    def reset(self, data_handler: DataHandler = None):
        """
        Resets all rating widgets
        """

        for key, widget in self.rating_widgets.items():
            if data_handler:
                state = data_handler.get_or_create_state(key, widget.create_state())
                widget.reset(state = state)
            else:
                widget.reset()


class RatingForm(BaseRatingForm, QWidget):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        grid = self.create_glottis_grid()

        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(grid)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setMinimumWidth(grid.width())
        scroll.setContentsMargins(0, 0, 0, 0)
        
        grid.setFixedWidth(scroll.width())
        self.setFixedWidth(scroll.width()+20)

        layout = QVBoxLayout(self)
        layout.addWidget(grid) # scroll

    def create_glottis_grid(self) -> QWidget:
        """
        Creates the form as grid of rating/selection widgets
        """

        grid = QWidget()
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.rating_widgets['closure'], 0, 0, 1, 3)
        grid_layout.addWidget(self.rating_widgets['wave'], 1, 1)
        grid_layout.addWidget(self.rating_widgets['amplitude'], 1, 0)
        grid_layout.addWidget(self.rating_widgets['vibrations'], 2, 0)
        grid_layout.addWidget(self.rating_widgets['supraglottis'], 2, 1)
        grid_layout.addWidget(self.rating_widgets['severity'], 3, 0, 1, 2)
        grid_layout.addWidget(self.rating_widgets['video_quality'], 4, 0, 1, 2)

        for widget in [self.rating_widgets['vibrations']]:
            widget.move(widget.x(), widget.y() - 60)

        right_side = QWidget()
        grid_layout.addWidget(right_side, 1, 2, 4, 1)

        layout = QVBoxLayout()
        layout.addWidget(self.rating_widgets['phase_closure'])
        layout.addWidget(self.rating_widgets['phasesym'])
        layout.addWidget(self.rating_widgets['periodicity'])
        layout.addWidget(self.rating_widgets['organic'])
        layout.addItem(QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding))
        layout.setContentsMargins(0, 0, 0, 0)
        right_side.setLayout(layout)

        for col in range(grid_layout.columnCount()):
            grid_layout.setColumnStretch(col, 1)
        
        grid_layout.addItem(QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding), 5, 0, 1, 3)

        grid.setLayout(grid_layout)

        return grid

    def next_tab(self):
        pass

    def previous_tab(self):
        pass


class TabbedRatingForm(BaseRatingForm, QTabWidget):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        grid = self.create_glottis_grid()

        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(grid)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setMinimumWidth(grid.width())
        scroll.setContentsMargins(0, 0, 0, 0)
        
        grid.setFixedWidth(scroll.width())
        self.setFixedWidth(scroll.width()+20)

        grid2 = self.create_other_grid()

        # Add tabs
        self.addTab(scroll, "Glottis")
        self.addTab(grid2, "Other")

    def create_glottis_grid(self) -> QWidget:
        """
        Creates the form as grid of rating/selection widgets
        """

        grid = QWidget()
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.rating_widgets['vibrations'], 2, 0)
        grid_layout.addWidget(self.rating_widgets['supraglottis'], 2, 1)
        grid_layout.addWidget(self.rating_widgets['wave'], 1, 1)
        grid_layout.addWidget(self.rating_widgets['amplitude'], 1, 0)
        grid_layout.addWidget(self.rating_widgets['closure'], 0, 0, 1, 3)
        
        right_side = QWidget()
        grid_layout.addWidget(right_side, 1, 2, 3, 1)

        layout = QVBoxLayout()
        layout.addWidget(self.rating_widgets['phase_closure'])
        layout.addWidget(self.rating_widgets['phasesym'])
        layout.addWidget(self.rating_widgets['periodicity'])
        layout.addItem(QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding))
        layout.setContentsMargins(0, 0, 0, 0)
        right_side.setLayout(layout)

        grid_layout.addItem(QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding), 5, 0, 1, 3)

        for col in range(grid_layout.columnCount()):
            grid_layout.setColumnStretch(col, 1)

        grid.setLayout(grid_layout)

        return grid
    
    def create_other_grid(self) -> QWidget:
        """
        Creates the questionare as grid of rating/selection widgets
        """

        grid = QWidget()
        grid_layout = QGridLayout()

        grid_layout.addWidget(self.rating_widgets['severity'], 0, 1, 1, 1)
        grid_layout.addWidget(self.rating_widgets['video_quality'], 1, 1, 1, 1)
        grid_layout.addWidget(self.rating_widgets['organic'], 0, 0, 2, 1)
        
        grid_layout.addItem(QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding), 3, 0, 1, 3)
        
        grid.setLayout(grid_layout)

        return grid

    def next_tab(self):
        self.setCurrentIndex((self.currentIndex() + 1) % self.count())

    def previous_tab(self):
        self.setCurrentIndex((self.currentIndex() - 1) % self.count())
    
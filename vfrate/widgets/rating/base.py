
from PySide6.QtWidgets import QWidget, QGroupBox, QCheckBox, QVBoxLayout, QHBoxLayout, QLabel, QLayout

import asyncio
from typing import List
from collections.abc import Callable
from PySide6.QtCore import QTimer

from ...core.states.base import State

class Timer:

    def __init__(self, timeout: int):

        self.tick = 0
        self.timeout = timeout

        self._callbacks : List[Callable[[]]] = []
        self._events : List[asyncio.Event] = []

        self.timer = QTimer()
        self.timer.timeout.connect(self.update)

        self.timer.start(timeout)
    
    def connect(self, func: Callable):
        self._callbacks.append(func)
    
    async def next_tick(self):
        event = asyncio.Event()

        self._events.append(event)
        
        await event.wait()
    
    def toggle(self, value):
        if value != self.timer.isActive():
            if value:
                self.timer.start(self.timeout)
            else:
                self.timer.stop()
    
    def update(self):
        """
        Updates the animation state
        """

        self.tick += 1

        for func in self._callbacks:
            func()
        
        # Notify about completion
        for event in self._events:
            event.set()

        self._events = []


class BaseRatingWidget(QGroupBox):
    """
    Base widget for rating vocal folds/glottis specific particularities
    """

    description = ""
    
    # set this to a enable automatic refreshing
    repaint_timeout : int = None

    state : State
    state_class = State

    def __init__(self, parent=None):
        self.state = self.create_state()
        
        super().__init__(self.title, parent=parent)

        self.setCheckable(True)
        self.clicked.connect(self.on_checkbox_clicked)

        layout = self.create_layout()

        self.initialize(layout)
        self.setLayout(layout)

        if self.repaint_timeout:
            self.repaint_timer = Timer(self.repaint_timeout)

            self.repaint_timer.connect(self._conditional_repaint)
        else:
            self.repaint_timer = None
        

        #import qdarktheme
        #from qdarktheme.qtpy.QtGui import QPalette
        #color = qdarktheme.load_palette("light").color(QPalette.ColorRole.Highlight)
        #self.setStyleSheet("QGroupBox {border-color: %s; background-color: white;}" % (color.name(), ))
    
    def create_state(self) -> State:
        """
        Creates a state for the widget
        """

        return self.state_class()
    
    def on_checkbox_clicked(self, value : bool):
        if self.state.assessable != value:
            self.state.assessable = value
            self.on_assessable_changed(value)

    @property
    def assessable(self):
        """
        Rating assessability status 
        """

        return self.state.assessable
    
    @assessable.setter
    def assessable(self, value):
        """
        Rating assessability status 
        """
        if self.state.assessable != value:
            self.state.assessable = value
            self.on_assessable_changed(value)

        self.setChecked(value)
    
    def create_layout(self) -> QLayout:
        """
        Creates the base layout of the widget
        """

        layout = QVBoxLayout()
        layout.setSpacing(0)

        return layout

    def initialize(self, layout : QLayout):
        """
        Initializes the widget by creating relevant labels, setting layout and linking events
        """

        self.header_label = self.create_header()
        self.setMinimumWidth(300)
        
        layout.addWidget(self.header_label)
    
    def create_description(self) -> QLabel:
        """
        Creates the layout for the widget header
        """

        return QLabel(self.description)

    def create_header_layout(self) -> QLayout:
        """
        Creates the layout for the widget header
        """

        label = QLabel(self.description)

        layout = QHBoxLayout()
        layout.addWidget(label)
        layout.setContentsMargins(0, 0, 0, 5)
        layout.setSpacing(0)

        return layout
    
    def create_header(self) -> QLabel:
        """
        Creates a container for the widget header
        """

        layout = self.create_header_layout()

        container = QWidget()
        container.setLayout(layout)

        return container
    
    def on_assessable_changed(self, value : bool):
        """
        Handles changing assessability
        """

        if self.repaint_timer:
            self.repaint_timer.toggle(value)

        self.repaint()
        
    def get_details_for_title(self):
        """
        Gives details on the current state
        
        The resulting string is used appended to the declared widget title
        """

        return ""

    def get_full_title(self):
        """
        Gives the widget title including details on the state
        """
        
        if not self.isChecked():
            suffix = "can't rate"
        else:
            suffix = self.get_details_for_title()

            if not suffix:
                return self.title

        return f"{self.title} — {suffix}"

    def repaint(self):
        """
        Repaints/updates the widget
        """

        self.setTitle(self.get_full_title())
    
    def repaint_required(self) -> bool:
        """
        Indicates whether the widget needs to be repainted
        """

        return False
    
    def _conditional_repaint(self):
        """
        Repaint the widget if required

        Used for timer based refreshing
        """

        if self.repaint_required():
            self.repaint()
    
    def reset(self, *, state: State = None):
        """
        Resets the widget to its initial state
        """

        if state is None:
            self.state.reset()
        else:
            if state.assessable != self.state.assessable:
                self.on_assessable_changed(state.assessable)
                self.setChecked(state.assessable)
            
            self.state = state

        self.repaint()

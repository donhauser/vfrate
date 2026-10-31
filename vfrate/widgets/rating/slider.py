
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QLabel, QSlider, QLayout, QHBoxLayout, QSpacerItem, QSizePolicy

from ... import core

from .base import BaseRatingWidget


class SliderMixin:
    """
    Slider-adjustable rating widget

    The plot is animated based on the slider position
    """

    slider_label: QSlider
    default_value: int = 0

    slider_captions: list[str] = []

    state_class = core.states.ValueState
    state: core.states.ValueState
    
    def initialize(self, layout : QLayout):
        """
        Initializes the widget by creating relevant labels, setting layout and linking events
        """

        super().initialize(layout)

        self.slider_label = self.create_slider()
        self.slider_caption_label = self.create_slider_caption()
        
        layout.addWidget(self.slider_label)
        layout.addWidget(self.slider_caption_label)

        self.on_value_choosen(None)

    def create_slider(self) -> QSlider:
        """
        Creates a slider as nested rating label
        """
        
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, 100)
        slider.setTickPosition(QSlider.TicksBelow)
        slider.setTickInterval(25)
        slider.setValue(self.default_value)

        slider.valueChanged.connect(self.onvaluechanged_slider)

        return slider

    def create_slider_caption(self) -> QWidget:
        """
        Create a caption label/named ticks for the slider
        """

        layout = QHBoxLayout()

        for i, text in enumerate(self.slider_captions):
            if i > 0:
                layout.addItem(QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)) 

            layout.addWidget(QLabel(text))

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        caption_label = QWidget()
        caption_label.setLayout(layout)

        return caption_label
        
    def onvaluechanged_slider(self, value: int):
        """
        Handles slider value changes
        """
        if self.state['value'] is None:
            self.on_value_choosen(value)
        
        # value from 0 to 100
        self.state['value'] = value

        self.repaint()
        
    def on_value_choosen(self, value: int):
        """
        Adjust the slider layout to indicate that no value was choosen yet
        """
        
        if value is None:
            self.slider_label.setStyleSheet("QSlider::handle:horizontal {background: gray;} QSlider::sub-page:horizontal {background: %s;}" % (core.colors.midlight,))
        else:
            self.slider_label.setStyleSheet("")
    
    def repaint(self):
        """
        Repaints/updates the widget and adjusts the slider position to the current state
        """

        if self.state['value'] != self.slider_label.value():
            value = self.state['value'] if self.state['value'] is not None else self.default_value
            self.slider_label.blockSignals(True)
            self.slider_label.setValue(value)
            self.slider_label.blockSignals(False)

        super().repaint()
    
    
    def reset(self, *, state: core.states.ValueState = None):
        """
        Resets the widget to its initial state
        """

        value = state['value'] if state is not None else None

        if value != self.state['value']:
            self.on_value_choosen(value)

        super().reset(state=state)
    

class BaseSliderRatingWidget(SliderMixin, BaseRatingWidget):
    pass

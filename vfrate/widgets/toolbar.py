
from PySide6.QtWidgets import QToolButton, QToolBar, QSpinBox, QHBoxLayout, QWidget, QLabel, QSlider, QSizePolicy, QCheckBox
from PySide6.QtCore import Qt

import qtawesome as qta


class NavigationToolBar(QToolBar):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.prev_button = self.get_previous_button()
        self.minor_prev_button = self.get_minor_previous_button()
        self.next_button = self.get_next_button()
        self.minor_next_button = self.get_minor_next_button()
        self.spinbox = self.get_spinbox()
        self.completness_checkbox = self.get_completeness_checkbox()

        self.prev_button.setDisabled(True)
        self.next_button.setDisabled(True)

        self.addWidget(self.prev_button)
        self.addWidget(self.minor_prev_button)
        self.addWidget(self.wrap_spinbox(self.spinbox))
        self.addWidget(self.minor_next_button)
        self.addWidget(self.next_button)
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.addWidget(spacer)
        self.addWidget(self.completness_checkbox)

    def get_previous_button(self):
        button = QToolButton()
        button.setText("Previous")
        button.setIcon(qta.icon("fa5s.arrow-left"))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)

        return button
    
    def get_minor_previous_button(self):
        button = QToolButton()
        button.setIcon(qta.icon("fa5s.angle-left"))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)

        return button

    def get_next_button(self):
        button = QToolButton()
        button.setText("Next")
        button.setIcon(qta.icon("fa5s.arrow-right"))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        
        return button
    
    def get_minor_next_button(self):
        button = QToolButton()
        button.setIcon(qta.icon("fa5s.angle-right"))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        
        return button
    
    def get_completeness_checkbox(self):
        box = QCheckBox()
        box.setText("Enforce completeness")
        box.setChecked(True)
        
        return box
    
    def get_spinbox(self):
        spinbox = QSpinBox()
        spinbox.setMinimum(0)
        spinbox.setMaximum(10000) # TODO update to correct amount of videos
        
        return spinbox
    
    def wrap_spinbox(self, spinbox: QSpinBox):        
        layout = QHBoxLayout()

        layout.addWidget(QLabel("Video:"))
        layout.addWidget(spinbox)
        layout.setContentsMargins(0,0,0,0)
        
        widget = QWidget()
        widget.setLayout(layout)

        return widget
    
    def set_current_index(self, index: int):
        self.spinbox.setValue(index)


class VideoToolBar(QToolBar):
    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.speed_slider = self.create_speed_slider()
        self.speed_slider.setMaximumWidth(200)

        self.play_button = self.get_play_button()
        self.rotate_cw_button = self.get_rotate_cw_button()
        self.rotate_ccw_button = self.get_rotate_ccw_button()

        self.addWidget(self.play_button)
        self.addWidget(self.rotate_cw_button)
        self.addWidget(self.rotate_ccw_button)
        self.addWidget(spacer)
        self.addWidget(self.speed_slider)
        self.addWidget(QLabel("Speed"))

    def get_play_button(self) -> QToolButton:
        button = QToolButton()
        button.setText("Play")
        button.setIcon(qta.icon("fa5s.play"))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        button.setCheckable(True)

        return button
    
    def get_rotate_cw_button(self) -> QToolButton:
        button = QToolButton()
        button.setIcon(qta.icon("fa5s.redo-alt"))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)

        return button
    
    def get_rotate_ccw_button(self) -> QToolButton:
        button = QToolButton()
        button.setIcon(qta.icon("fa5s.undo-alt"))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)

        return button
    
    def create_speed_slider(self) -> QSlider:
        slider = QSlider(Qt.Horizontal)
        slider.setRange(25, 400)
        slider.setTickPosition(QSlider.TicksBelow)
        slider.setTickInterval(25)
        slider.setValue(100)

        return slider

    def set_playing(self, value: bool):
        if value:
            self.play_button.setIcon(qta.icon("fa5s.pause"))
        else:
            self.play_button.setIcon(qta.icon("fa5s.play"))
        
        self.play_button.setChecked(value)
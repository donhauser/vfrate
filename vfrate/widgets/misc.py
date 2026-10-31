import os
import datetime
from pathlib import Path

from PySide6.QtWidgets import QLabel, QGridLayout, QSizePolicy, QGroupBox
from PySide6.QtCore import Qt

import qtawesome as qta

import qdarktheme
from qdarktheme.qtpy.QtGui import QPalette


class CustomGroupBox(QGroupBox):
    """
    A groupbox that indicates mouse hovering
    """
    
    def __init__(self):
        super().__init__()
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def enterEvent(self, event):
        color = qdarktheme.load_palette("light").color(QPalette.ColorRole.Button)

        # set the background color while hovering
        self.setStyleSheet("QGroupBox { background: %s; }" % (color.name(),))

    def leaveEvent(self, event):
        # reset the background
        self.setStyleSheet("")
    

class FileLabelWidget(CustomGroupBox):
    """
    A widget visualizing a selectable file, showing filename, date, and path
    """

    def __init__(self, path: Path):
        super().__init__()

        self.path = path
        
        self.icon_label = self.create_icon()
        self.name_label = self.create_name()
        self.date_label = self.create_date()
        self.path_label = self.create_path()
        
        layout = QGridLayout(self)
        layout.setSpacing(0)
        
        layout.addWidget(self.icon_label, 0, 0, 2, 1)
        layout.addWidget(self.name_label, 0, 1)
        layout.addWidget(self.date_label, 0, 2)
        layout.addWidget(self.path_label, 1, 1, 1, 2)
        
        self.setContentsMargins(5, 5, 5, 5)
    
    def create_name(self) -> QLabel:
        label = QLabel(self.path.name)

        label.setStyleSheet("font-weight: bold;")
        label.setContentsMargins(0, 0, 0, 0)
        label.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Minimum)

        return label
    
    def create_date(self) -> QLabel:
        timestamp = os.path.getmtime(self.path) # last modified time
        date = datetime.datetime.fromtimestamp(timestamp).strftime("%d.%m.%Y")

        label = QLabel(date)

        label.setContentsMargins(0, 0, 0, 0)
        label.setAlignment(Qt.AlignmentFlag.AlignRight)

        return label
    
    def create_path(self) -> QLabel:
        label = QLabel(str(self.path.parent))
        
        label.setContentsMargins(0, 0, 0, 0)

        return label
    
    def create_icon(self) -> QLabel:
        icon = qta.icon("fa5s.file")

        label = QLabel()
        label.setPixmap(icon.pixmap(32, 32))
        label.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding)

        return label
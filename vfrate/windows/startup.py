
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QSizePolicy, QSpacerItem, QScrollArea, QFrame
from PySide6.QtGui import QIcon

from . import MainWindow
from .. import control, widgets, core


class StartupWindow(QWidget):
    """
    Show a window for the initial selection of a suitable file
    """

    def __init__(self):
        super().__init__()

        self.file_handler = control.files.FileHandler()

        self.setWindowTitle(core.APPLICATION_NAME)
        self.setWindowIcon(QIcon(str(core.RESOURCES_DIR / 'icon.png')))
        self.setGeometry(100, 100, 800, 500)
        
        self.title_label = self.create_title()
        self.left_widget = self.create_file_section()
        self.right_widget = self.create_action_section()
        container = self.create_container([self.left_widget, self.right_widget])
        
        layout = QVBoxLayout(self)
        layout.addWidget(self.title_label)
        layout.addWidget(container)
    
    def create_title(self) -> QLabel:
        """
        Creates a title label containing the application name
        """

        label = QLabel(f"{core.APPLICATION_NAME} - HSV Rating", self)
        label.setStyleSheet("font-size: 20px;")
        label.setSizePolicy(label.sizePolicy().horizontalPolicy(), QSizePolicy.Fixed)

        return label
    
    def create_heading(self, text) -> QLabel:
        """
        Creates a heading label containing the given text
        """

        label = QLabel(text, self)
        label.setStyleSheet("font-size: 16px;")

        return label
    
    def create_container(self, widgets: list[QWidget]) -> QWidget:
        """
        Creates a horizontal container containing the given widgets
        """

        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)

        for widget in widgets:
            layout.addWidget(widget)

        container.setLayout(layout)
        
        return container

    def create_file_section(self) -> QWidget:
        """
        Creates a scrollable section listing the recent files
        """

        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.create_heading("Recently Opened Files"))
        
        for path in self.file_handler.get_recent_files():
            file_label = widgets.misc.FileLabelWidget(path)
            file_label.mousePressEvent = lambda event, p=path: self.on_recent_file_selected(p)
            layout.addWidget(file_label)
        
        layout.addItem(QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding))

        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(widget)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setContentsMargins(0, 0, 0, 0)
        
        return scroll

    def create_action_section(self):
        """
        Creates a section listing the possible actions like "open"
        """

        widget = QWidget()
        layout = QVBoxLayout(widget)
        choose_button = QPushButton("Choose from file")
        choose_button.clicked.connect(self.on_open)
        
        layout.addWidget(self.create_heading("Actions"))
        layout.addWidget(choose_button)
        layout.addStretch()

        return widget
    
    def init_main_window(self) -> MainWindow:
        """
        Initiate a new MainWindow
        """

        window = MainWindow()
        return window

    def on_recent_file_selected(self, path: str):
        """
        Handles the selection of a recent file
        """

        self.setDisabled(True)

        window = self.init_main_window()
        window.open(path)
        self.close()
        window.showMaximized()

    def on_open(self):
        """
        Handles opening by choosing a file
        """

        self.setDisabled(True)

        window = self.init_main_window()
        window.show_open_dialog()
        self.close()
        window.showMaximized()

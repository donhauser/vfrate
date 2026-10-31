
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QSplitter, QFileDialog, QMessageBox, QVBoxLayout, QSizePolicy, QDialog, QLabel, QComboBox, QPushButton, QCheckBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeyEvent, QKeySequence, QIcon

from pathlib import Path

import os

from .. import widgets, control, core


class MainWindow(QMainWindow):
    """
    Window showing a HSV video rating tool

    The window is composite of a simple video player for analysing HSV videos
    and a modern UI-enhanced questionaire on the right side.
    """

    def __init__(self, tabbed_form=True):
        """
        Creates a HSV video rating window 
        """
        
        self._unsaved_changes = False
        self._ignored_warnings = {}
        self.tabbed_form = tabbed_form

        super().__init__()

        self.setWindowTitle(core.APPLICATION_NAME)
        self.setWindowIcon(QIcon(str(core.RESOURCES_DIR / 'icon.png')))

        self.video_widget = widgets.video.GlottisVideoWidget()
        
        self.file_handler = control.files.FileHandler()

        self.rating_form = self.get_rating_form()
        self.control_bar = self.get_control_bar()

        self.control_bar.minor_next_button.clicked.connect(self.rating_form.next_tab)
        self.control_bar.minor_prev_button.clicked.connect(self.rating_form.previous_tab)
        self.control_bar.completness_checkbox.clicked.connect(self.refresh_control_bar)

        self.setCentralWidget(self.create_splitter())

        self._create_menu()

        # Install event filter on the application level to handle key events
        QApplication.instance().installEventFilter(self)
    
    @property
    def data_handler(self) -> control.DataHandler:
        """
        Manager instance for the rating states
        """
        return self._data_handler
    
    @data_handler.setter
    def data_handler(self, data_handler: control.DataHandler):
        """
        Sets the associated data handler instance and updates required UI interactions
        """
        self._data_handler = data_handler
        
        self.control_bar.next_button.clicked.connect(data_handler.select_next)
        self.control_bar.prev_button.clicked.connect(data_handler.select_previous)
        self.control_bar.spinbox.valueChanged.connect(data_handler.set_current_index)

        data_handler.add_index_changed_listener(self.on_index_changed)
        data_handler.add_state_listener(self.on_state_changed)
        
        if len(data_handler):
            self.on_index_changed(data_handler.current_index)

    def eventFilter(self, obj, event):
        """
        Filter for handling key events
        """

        if event.type() == QKeyEvent.Type.KeyPress:
            return self.handle_key_event(event)
        return super().eventFilter(obj, event)
    
    def create_splitter(self):
        """
        Creates a splitter showing the video on the left and the rating form on the right
        """

        widget = QWidget()
        layout = QVBoxLayout()
        layout.addWidget(self.rating_form)
        layout.addWidget(self.control_bar)
        widget.setLayout(layout)
        widget.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum))

        # Splitter to divide the window into two parts
        splitter = QSplitter(Qt.Orientation.Horizontal)

        splitter.addWidget(self.video_widget)
        splitter.addWidget(widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 0)

        return splitter
    
    def get_rating_form(self):
        """
        Creates the rating form
        """

        if self.tabbed_form:
            return widgets.form.TabbedRatingForm()
        else:
            return widgets.form.RatingForm()
    
    def get_control_bar(self):
        """
        Creates the control bar for the rating form
        """

        return widgets.toolbar.NavigationToolBar()
    
    def on_index_changed(self, index: int):
        """
        Handles the selection of a different video
        """

        self.rating_form.reset(data_handler=self.data_handler)

        try:
            self._load_video(index)
        except FileNotFoundError as e:
            self._show_warning_dialog("invalid_video_path", str(e))
        
        self.refresh_control_bar()

        states = self.data_handler.get_states()

        for key in self.rating_form.rating_widgets:
            if states[key]:
                self.on_state_changed(key, states[key])
    
    def _load_video(self, index):
        """
        Loads the video with the given index into the player and resets the rating widgets
        """

        path = self.data_handler.current_video_path

        if not os.path.exists(path):
            raise FileNotFoundError(f"Video not found at path: {path}")

        self.video_widget.load(path)

    def _show_warning_dialog(self, key, message):
        """
        Shows a warning with the possibility to ignore it if reoccuring.
        """

        if self._ignored_warnings.get(key, False):
            return

        message_box = QMessageBox(self)
        message_box.setIcon(QMessageBox.Icon.Warning)
        message_box.setWindowTitle("Warning")
        message_box.setText(str(message))
        message_box.setStandardButtons(QMessageBox.StandardButton.Ok)

        checkbox = QCheckBox("Do not show again")
        message_box.setCheckBox(checkbox)

        message_box.exec()

        if checkbox.isChecked():
            self._ignored_warnings[key] = True
    
    def on_state_changed(self, key: str, state: core.base.State):
        """
        Handles UI updates that are required through state changes (triggered by the data handler)
        """

        self._unsaved_changes = True

        # The open/closed phase difference for certain types of (incomplete) glottal closure can't be rated
        if key == 'closure':

            for widget in self.rating_form.rating_widgets.values():
                if isinstance(widget, widgets.rating.BaseAdjustableRatingWidget):
                    continue

                if isinstance(widget, widgets.rating.BaseImageRatingWidget):
                    widget.glottal_closure = state['choice'] or core.definitions.DEFAULT_GLOTTAL_CLOSURE
                    widget.repaint()

            # prevent changing previously rated features 
            if not self.data_handler.is_valid():
                phase_widget = self.rating_form.rating_widgets['phase_closure']

                is_unclosed = state['choice'] in ['spindle', 'irregular', 'incomplete']

                if is_unclosed and not phase_widget.state.is_valid():
                    phase_widget.assessable = False
                    phase_widget.repaint()
                elif not is_unclosed and not phase_widget.assessable:
                    phase_widget.assessable = True
                    phase_widget.repaint()
        
        self.refresh_control_bar()
    
    def refresh_control_bar(self):
        """
        Updates the control bar based on the validity of the current recording's states
        """
        
        max_index = self.data_handler.total_videos - 1

        has_next = self.data_handler.current_index < max_index
        has_prev = self.data_handler.current_index > 0

        if self.control_bar.completness_checkbox.isChecked():
            allow_next = self.data_handler.is_valid() and has_next
            
            fb = max(self.data_handler.get_indices(valid=True) + [-1]) + 1
            high_index = min(self.data_handler.get_indices(valid=False) + [fb, max_index])

            self.control_bar.next_button.setDisabled(not allow_next)
            self.control_bar.spinbox.setMaximum(high_index)
        else:
            self.control_bar.next_button.setDisabled(not has_next)
            self.control_bar.spinbox.setMaximum(max_index)

        self.control_bar.prev_button.setDisabled(not has_prev)
        self.control_bar.set_current_index(self.data_handler.current_index)
    
    def _create_actions(self):
        """
        Creates actions for the menu
        """

        self.open_action = QAction("Open", self, shortcut=QKeySequence.StandardKey.Open)
        self.save_action = QAction("Save", self, shortcut=QKeySequence.StandardKey.Save)
        self.save_as_action = QAction("Save As", self, shortcut=QKeySequence.StandardKey.SaveAs)
        self.export_action = QAction("Export", self)
        self.about_action = QAction("About", self)

        self.open_action.triggered.connect(self.show_open_dialog)
        self.save_action.triggered.connect(self.save_or_show_save_as_dialog)
        self.save_as_action.triggered.connect(self.show_save_as_dialog)
        self.export_action.triggered.connect(self.show_export_dialog)
        self.about_action.triggered.connect(self.about)
    
    def _populate_recent_files_menu(self, menu):
        """
        Populates the recent files menu with dummy actions
        """

        self.recent_file_actions = []

        for i in range(self.file_handler.RECENT_FILES_LIMIT):
            self.recent_file_actions.append(QAction(self, visible=False, triggered=self.on_open_recent_file))
            menu.addAction(self.recent_file_actions[i])
        
        self.update_recent_files()

    def _create_menu(self):
        """
        Creates the main menu
        """

        menu = self.menuBar()
        file_menu = menu.addMenu("File")
        help_menu = menu.addMenu("Help")

        self._create_actions()

        file_menu.addAction(self.open_action)
        open_recent_menu = file_menu.addMenu("Open Recent")
        file_menu.addAction(self.save_action)
        file_menu.addAction(self.save_as_action)
        file_menu.addAction(self.export_action)
        
        help_menu.addAction(self.about_action)
        
        self._populate_recent_files_menu(open_recent_menu)
    
    def select_column(self, columns: list, text = "Select the video column"):
        dialog = QDialog(self)
        dialog.setWindowTitle(text)
        layout = QVBoxLayout(dialog)

        layout.addWidget(QLabel(text))

        combo = QComboBox(dialog)
        combo.addItems(columns)
        layout.addWidget(combo)

        button = QPushButton("OK", dialog)
        layout.addWidget(button)

        button.clicked.connect(lambda: dialog.accept())

        dialog.exec_()

        return combo.currentText()
    
    def open(self, path: Path | str):
        """
        Handles the file opening
        """

        path = Path(path)
        os.chdir(path.parent)

        match(path.suffix):
            case ".csv":
                columns = control.DataHandler.read_csv_columns(path)
                col = self.select_column(columns)
                self.data_handler = control.DataHandler.from_csv(path, col)
            case ".xlsx":
                columns = control.DataHandler.read_excel_columns(path)
                col = self.select_column(columns)
                self.data_handler = control.DataHandler.from_excel(path, col)
            case ".json":
                self.data_handler = control.DataHandler.from_json(path)
                
                try:
                    # select the most recent rating
                    self.data_handler.current_index = self.data_handler.last_valid_index
                except:
                    pass
            case _:
                ValueError(f"Unsupported file format {path.suffix}")
        
        self.file_handler.current_file = path
        self.statusBar().showMessage(f"{path.name} loaded", 2000)
        self.setWindowTitle(f"{path.name} - {core.APPLICATION_NAME}")
        
        self._unsaved_changes = False

    def show_open_dialog(self):
        """
        Shows a dialog for file opening
        """

        formats = [
            "All Supported Formats (*.xlsx *.csv *.json)",
            "Excel and CSV Files (*.xlsx *.csv)",
            "Saved Ratings (*.json)"
        ]

        path, _ = QFileDialog.getOpenFileName(self, "Open File", "", ";;".join(formats))
        
        if path:
            try:
                self.open(path)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load file:\n{e}")
    
    def save_or_show_save_as_dialog(self):
        if self.file_handler.current_file.suffix.lower() == '.json':
            self.save(self.file_handler.current_file)
        else:
            self.show_save_as_dialog()
    
    def show_save_as_dialog(self):
        """
        Shows a dialog for saving the file under the desired name
        """

        options = QFileDialog.Options()
        
        path, _ = QFileDialog.getSaveFileName(self, "Save File", "", "All Files(*);;JSON Files(*.json)", "JSON Files(*.json)", options = options)
        
        if path:
            self.save(path)
    
    def save(self, path: Path | str):
        """
        Handles file saving
        """

        path = Path(path)

        # saving other formats than json is not supported yet
        if path.suffix.lower() != '.json':
            path = Path(f"{path}.json")

        self.data_handler.save_json(path, indent=4)
        self.file_handler.current_file = path
        self.statusBar().showMessage(f"Saved {path.name}", 2000)
        self.setWindowTitle(f"{path.name} - {core.APPLICATION_NAME}")

        self._unsaved_changes = False
    
    def show_export_dialog(self):
        """
        Shows a dialog for saving the file under the desired name
        """

        options = QFileDialog.Options()
        dir = str(self.file_handler.current_file.parent)

        path, _ = QFileDialog.getSaveFileName(self, "Export", dir, "All Files(*);;Table(*.xlsx)", "Table(*.xlsx)", options = options)
        
        if path:
            self.export(path)
    
    def export(self, path: Path | str):
        """
        Handles file saving
        """

        path = Path(path)

        # saving other formats than json is not supported yet
        if path.suffix.lower() != '.xlsx':
            path = Path(f"{path}.xlsx")

        self.data_handler.export_xlsx(path)
        self.statusBar().showMessage(f"Exported {path.name}", 2000)
        
    def closeEvent(self, event):
        if self._unsaved_changes:
            reply = QMessageBox.question(
                self,
                "Unsaved Changes",
                "You have unsaved changes. Are you sure you want to quit?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()  
    
    def handle_key_event(self, event: QKeyEvent):
        """
        Handles key events to ease the interaction with the video player and form
        """

        match event.key():
            case Qt.Key.Key_Space:
                self.video_widget.toggle_playback()
            case Qt.Key.Key_Tab:
                self.rating_form.next_tab()
            case Qt.Key.Key_Left:
                self.video_widget.select_previous_frame()
            case Qt.Key.Key_Right:
                self.video_widget.select_next_frame()
            case _:
                return False
        
        event.accept()
        return True
    
    def on_open_recent_file(self):
        """
        Handles the selection of a recent file option in the menu
        """

        if action := self.sender():
            self.open(action.data())

    def about(self):
        """
        Shows an 'About' box displaying information about the software
        """

        QMessageBox.about(self, "About", "VFrate is a tool for fast HSV-rating.\n© 2025 University Hospital Erlangen")

    def update_recent_files(self):
        """
        Updates the recent files menu
        """

        files = self.file_handler.get_recent_files()

        for i, action in enumerate(self.recent_file_actions):
            try:
                action.setText(files[i].name)
                action.setData(files[i])
                action.setVisible(True)
            except IndexError:
                action.setVisible(False)

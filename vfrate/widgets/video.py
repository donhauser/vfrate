
from os import PathLike

from PySide6.QtWidgets import QVBoxLayout, QWidget, QScrollBar, QGraphicsScene, QGraphicsView
from PySide6.QtMultimediaWidgets import QGraphicsVideoItem
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtCore import Qt, QUrl

from .toolbar import VideoToolBar


class GlottisVideoWidget(QWidget):
    """
    Video player widget for glottis recordings 
    """

    def __init__(self):
        """
        Creates a widget for playing glottis video recordings 
        """

        super().__init__()

        self.video_item = QGraphicsVideoItem()
        self.media_player = QMediaPlayer()
        self.media_player.setVideoOutput(self.video_item)
        self.media_player.mediaStatusChanged.connect(self.on_media_changed)
        self.media_player.positionChanged.connect(self.on_position_changed)
        self.media_player.setLoops(-1) # loop forever

        scene = QGraphicsScene(self)
        scene.addItem(self.video_item)

        self.graphics_view = QGraphicsView(scene)
        self.graphics_view.setStyleSheet("background-color:black;")
        self.graphics_view.setMinimumWidth(500)
        
        self.scroll_bar = QScrollBar()
        self.scroll_bar.setOrientation(Qt.Orientation.Horizontal)
        self.scroll_bar.sliderMoved.connect(self.on_scroll)

        self.tool_bar = VideoToolBar()
        self.tool_bar.play_button.clicked.connect(self.on_play_button)
        self.tool_bar.rotate_cw_button.clicked.connect(self.rotate_cw)
        self.tool_bar.rotate_ccw_button.clicked.connect(self.rotate_ccw)
        self.tool_bar.speed_slider.valueChanged.connect(self.on_valuechanged_speed_slider)
        
        layout = QVBoxLayout(self)
        layout.addWidget(self.graphics_view)
        layout.addWidget(self.scroll_bar)
        layout.addWidget(self.tool_bar)

        self.mousePressEvent = lambda _: self.toggle_playback()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.graphics_view.fitInView(self.video_item, Qt.AspectRatioMode.KeepAspectRatio)

    def load(self, path : str | PathLike[str]):
        """
        Loads the video from the given path into the player
        """

        video_url = QUrl.fromLocalFile(path)
        self.media_player.setSource(video_url)

        self.media_player.pause()

    def on_media_changed(self, status):
        """
        Handles a change of the video source, e.g. by loading a new video
        """

        
        # TODO
        if status == QMediaPlayer.MediaStatus.LoadedMedia:
            pass

        self.graphics_view.resetTransform()
        self.graphics_view.fitInView(self.video_item, Qt.AspectRatioMode.KeepAspectRatio)

        duration_ms = self.media_player.duration()

        if duration_ms > 0:
            duration_seconds = duration_ms
            self.scroll_bar.setMaximum(duration_seconds)
            self.scroll_bar.setValue(0)

    def on_position_changed(self, position_ms):
        """
        Handles changes in the frame slider
        """

        position_seconds = position_ms
        self.scroll_bar.setValue(position_seconds)
    
    def on_scroll(self, value):
        """
        Seek the video when the scroll bar is moved
        """

        self.media_player.setPosition(value)
    
    def on_play_button(self):
        self.toggle_playback()
    
    def on_valuechanged_speed_slider(self, value: int):
        self.media_player.setPlaybackRate(value/100)
    
    
    def _select_frame(self, step: int):
        total = self.media_player.duration()

        pos = (self.media_player.position() + step) % total
        
        self.media_player.setPosition(pos)

    def select_previous_frame(self):
        self._select_frame(-250)

    def select_next_frame(self):
        self._select_frame(250)

    def toggle_playback(self, play=None):
        """
        Starts/stops the player
        """

        if play is None:
            play = self.media_player.isPlaying()
        
        self.tool_bar.set_playing(not play)

        if play:
            self.media_player.pause()
        else:
            self.media_player.play()

    def rotate_cw(self):
        self.graphics_view.rotate(90)

    def rotate_ccw(self):
        self.graphics_view.rotate(-90)
    
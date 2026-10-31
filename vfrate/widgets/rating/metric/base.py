from PySide6.QtWidgets import QLayout
from PySide6.QtCore import Qt, QPoint, QTimer
from PySide6.QtGui import QMouseEvent

import matplotlib
import matplotlib.artist

from ..base import BaseRatingWidget
from .... import core
from ...plotting.images import ImagePlotWidget


class BaseImageRatingWidget(BaseRatingWidget):
    """
    Base widget for rating vocal folds/glottis specific particularities
    """

    # Position of the last clicked pixel
    click_position : core.Point = None
    # Position of the most recent mouse position
    mouse_position : core.Point = None
    # Most recent buttons mouse
    mouse_buttons : Qt.MouseButton

    repaint_timeout = 30

    def __init__(self, **kwargs):
        self.image_plot : ImagePlotWidget = None

        self.mouse_buttons = Qt.MouseButton.NoButton
        self.mouse_enabled = True

        self._glottal_closure: str = core.definitions.DEFAULT_GLOTTAL_CLOSURE

        super().__init__(**kwargs)

    @property
    def image(self) -> core.images.GlottisImage:
        """
        Image that is used as background for the plot
        """

        return core.images.get_glottis_image(self._glottal_closure)
    
    @property
    def glottal_closure(self):
        return self._glottal_closure
    
    @glottal_closure.setter
    def glottal_closure(self, value):
        if self._glottal_closure != value:
            self._glottal_closure = value

            self.image_plot.image = self.image.image
            self.image_plot.reset()
    
    def initialize(self, layout : QLayout):
        """
        Initializes the widget by creating relevant labels, setting layout and linking events
        """

        super().initialize(layout)

        self.setMaximumHeight(200) # 250

        self.image_plot = self.create_image_plot(self.image.image)
        
        layout.addWidget(self.image_plot)

        self.initialize_image_plot()

        self.add_events()

    def on_assessable_changed(self, state : bool):
        """
        Handles changing assessability
        """

        self.image_plot.setDisabled(not state)

        super().on_assessable_changed(state)
    
    def create_image_plot(self, image : core.images.Image) -> ImagePlotWidget:
        """
        Creates an image plot widget
        """
        return ImagePlotWidget(image)
    
    def initialize_image_plot(self):
        """
        Initializes the image plot
        """

        self.artists = self.draw(self.image_plot.axes)

        for artist in self.artists.values():
            self.image_plot.blit_manager.add_artist(artist)
    
    def add_events(self):
        """
        Links required events for mouse interaction with the plot
        """

        self.image_plot.mousePressEvent = self.onmousepress_image
        self.image_plot.mouseReleaseEvent = self.onmouserelease_image
        self.image_plot.mouseMoveEvent = self.onmove_image
        self.image_plot.leaveEvent = self.onleave_image

        # enable mouse move event
        self.image_plot.setMouseTracking(True)

    def draw(self, ax: matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws animated shapes into the given axes (for matplotlib blitting)
        """
        
        return {}
    
    def get_grayscale(self):
        return not self.assessable or not self.state.is_valid() and not self.mouse_position

    def repaint(self):
        """
        Repaints/updates the widget and the nested plot by blitting
        """

        if (grayscale := self.get_grayscale()) != self.image_plot.grayscale:
            self.image_plot.grayscale = grayscale

            self.image_plot.reset()
        else:
            # call matplotlib blitting outside of event loop
            QTimer.singleShot(0, self._async_blit_reset)

        super().repaint()

    def _async_blit_reset(self):
        """
        Triggers matlab refresh
        """
        self.image_plot.blit_manager.reset()
    
    def repaint_required(self) -> bool:
        """
        Indicates whether the widget needs to be repainted
        """

        # check for hovering
        return self.underMouse()
    
    def compute_relative_position(self, pos : QPoint) -> core.Point:
        """
        Computes the relative (pixel) position of the given QT-point within the plot
        """

        size = self.image_plot.size()

        # compute real size of the plot
        bbox = self.image_plot.axes.get_window_extent().transformed(self.image_plot.figure.dpi_scale_trans.inverted())
        width, height = bbox.width*100, bbox.height*100
        
        dw = size.width() - width
        dh = size.height() - height

        xlim = self.image_plot.axes.get_xlim()
        ylim = self.image_plot.axes.get_ylim()[::-1]

        x = (pos.x() - dw/2)/width*(xlim[1]-xlim[0]) + xlim[0]
        y = (pos.y() - dh/2)/height*(ylim[1]-ylim[0]) + ylim[0]

        return core.Point(x, y)
    
    def onmousepress_image(self, event : QMouseEvent):
        """
        Handles the mouse down / click event within the plot
        """

        if self.mouse_enabled:
            self.click_position = self.compute_relative_position(event.pos())
            
            self.compute_state()
        
    def onmouserelease_image(self, event : QMouseEvent):
        """
        Handles the mouse up event within the plot
        """

        self.click_position = None
        
    def onmove_image(self, event : QMouseEvent):
        """
        Handles mouse movement within the plot
        """

        if self.mouse_enabled:
            self.mouse_position = self.compute_relative_position(event.pos())
            self.mouse_buttons = event.buttons()
            self.click_position = None
            
            if self.mouse_buttons != Qt.MouseButton.NoButton:
                self.compute_state()

    def onleave_image(self, event : QMouseEvent):
        """
        Handles the hovering outside of the plot
        """

        self.mouse_position = None
        self.mouse_buttons = Qt.MouseButton.NoButton

        self.repaint()

        super().leaveEvent(event)

    def compute_state(self):
        """
        (Re)-computes the state of the rating widget
        """

        pass

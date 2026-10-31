
from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent

from collections.abc import Iterable

from .base import BaseChoiceWidget
from ..grid import BaseGridMixin
from ...labels import ImageLabel
from .... import core


class BaseImageSelectionWidget(BaseGridMixin, BaseChoiceWidget):
    """
    Base widget for selecting one out of several indicative images (nominal rating)
    """
    
    # Key of the currently hovered image
    hovered : str = None
    # Mapping of nominal keys to indicative images
    image_labels : dict[str, ImageLabel]
    
    def __init__(self, **kwargs):
        """
        Creates a widget for nominal image selection
        """
        
        self.hovered = None
        self.position = None
        self.image_labels = {}
        
        super().__init__(**kwargs)

    @property
    def images(self) -> dict[str, core.images.Image]:
        """
        Mapping of nominal keys to images
        """

        raise NotImplementedError()
    
    def create_grid_layout(self, labels : Iterable[tuple]):# -> QLayout:
        """
        Creates a grid layout containing  the given labels
        """

        grid = super().create_grid_layout(labels)

        grid.setSpacing(0)

        return grid
    
    def generate_labels(self) -> Iterable[tuple[ImageLabel, QLabel]]:
        """
        Uses the nominal keys to generate an image and text label for QT
        """
        
        for key, text in self.names.items():

            image = self.images[key]

            self.image_labels[key] = image_label = self.create_image(image)
            text_label = self.create_text(text)
            
            self.add_events(image_label, key)

            yield image_label, text_label
    
    def create_text(self, text : str) -> QLabel:
        """
        Creates a text label for showing rating-based details
        """
        
        label = QLabel(text)

        label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        return label
    
    def create_image(self, image : core.images.Image) -> ImageLabel:
        """
        Creates an image label
        """

        return ImageLabel(image, saturation=0)
    
    def add_events(self, image_label, key):
        """
        Links required events for mouse interaction with the plot
        """

        image_label.mousePressEvent = lambda event: self.onclick_image(key, event)
        image_label.mouseMoveEvent = lambda event: self.onmove_image(key, event)
        image_label.leaveEvent = lambda event: self.onleave_image(key, event)

        # enable mouse move event
        image_label.setMouseTracking(True)
    
    def onmove_image(self, key : str, event : QMouseEvent):
        """
        Handles mouse movement over the image with the given nominal key
        """
        
        self.hovered = key
        self.repaint()
        
    def onleave_image(self, key : str, event : QMouseEvent):
        """
        Handles mouse leaving of the image with the given nominal key
        """

        self.hovered = None
        self.repaint()

    def onclick_image(self, key : str, event : QMouseEvent):
        """
        Handles clicking the image with the given nominal key
        """

        self.state['choice'] = key
        self.repaint()
    
    def repaint(self):
        """
        Repaints/updates the widget

        Sets the images' saturation to indicate selection and hovering
        """

        for key, label in self.image_labels.items():
            if not self.assessable:
                label.saturation = 0
                continue

            if self.state['choice'] == key:
                label.saturation = 1
            elif self.hovered == key:
                label.saturation = 0.5
            else:
                label.saturation = 0
        
        super().repaint()


class GlottalClosureSelectionWidget(BaseImageSelectionWidget):
    """
    Base widget for selecting the kind/shape of glottis closure from indicative images
    """

    title = "Glottal Closure"
    description = 'Appearance of the glottal gap in closed position'
    
    # different kinds/shapes of glottis closure
    names = core.definitions.GLOTTAL_CLOSURE_NAMES

    images = core.images.GLOTTAL_CLOSURE
    
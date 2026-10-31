from PySide6.QtWidgets import QLayout, QComboBox

from .base import BaseChoiceWidget
from .... import core
from ...labels import ImageLabel


class BaseImageComboboxWidget(BaseChoiceWidget):
    """
    Base widget for rating vocal folds/glottis specific particularities
    """

    @property
    def images(self) -> dict[str, core.images.Image]:
        """
        Mapping of nominal keys to images
        """

        raise NotImplementedError()
    
    @property
    def default_value(self) -> str:
        return list(self.names.keys())[0]
    
    def initialize(self, layout : QLayout):
        """
        Initializes the widget by creating relevant labels, setting layout and linking events
        """

        super().initialize(layout)

        self.image_label = self.create_image(self.images[self.default_value])
        self.combobox = self.create_combobox()

        self.combobox.activated.connect(self.on_activated_combobox)

        layout.addWidget(self.image_label)
        layout.addWidget(self.combobox)
    
    def create_combobox(self) -> QComboBox:
        combobox = QComboBox()
        combobox.addItems(["Please Select"] + list(self.names.values()))
        return combobox

    def create_image(self, image : core.images.Image) -> ImageLabel:
        """
        Creates an image label
        """

        label = ImageLabel(image, saturation=0)
        
        return label
    
    def on_activated_combobox(self, index: int):
        """
        Handles slider value changes
        """
        if index > 0:
            self.state['choice'] = list(self.names.keys())[index - 1]
        else:
            self.state['choice'] = None

        self.repaint()
    
    def repaint(self):
        saturation = 0

        if self.state['choice'] is not None:
            key = self.state['choice']
            
            if self.assessable:
                saturation = 1
            
            index = list(self.names.keys()).index(key)

            self.combobox.setCurrentIndex(index + 1)
        else:
            key = self.default_value
            
            self.combobox.setCurrentIndex(0)
        
        self.image_label.saturation = saturation
        self.image_label.image = self.images[key]

        return super().repaint()

from .. import core

from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QPixmap


class ImageLabel(QLabel):
    """
    Adatper widget for displaying images as labels in QT
    """

    # current saturation value
    _saturation : float = None

    def __init__(self, image : core.images.Image, saturation=None, **kwargs):
        """
        Creates the given image as label
        """

        self._image = image
        self._saturation = saturation

        super().__init__(**kwargs)

        # make the image resizeable (down to 50x50)
        self.setScaledContents(True)
        self.setMinimumSize(50, 50)

        self._update_pixmap()

    def hasHeightForWidth(self):
        """
        Indicates whether the image width is used to compute the height
        """
        return True

    def heightForWidth(self, width):
        """
        Use the image width to compute the corresponding height, maintaining the image's aspect ratio
        """

        ratio = self.pixmap().height() / self.pixmap().width()

        return int(width * ratio)

    @property
    def image(self) -> core.images.Image:
        """
        Image to be shown
        """

        return self._image
    
    @image.setter
    def image(self, value : core.images.Image):
        """
        Image to be shown
        """

        self._image = value
        self._update_pixmap()

    @property
    def saturation(self):
        """
        Saturation of the shown image
        """

        return self._saturation
    
    @saturation.setter
    def saturation(self, value):
        """
        Saturation of the shown image
        """

        if value != self._saturation:
            self._saturation = value
            self._update_pixmap()

    def get_filters(self):
        """
        Determine image filters based on the attributes of the class instance
        """

        filters = [core.images.filters.CropFilter(*core.images.GLOTTIS_ROI[0], *(core.images.GLOTTIS_ROI[1] - core.images.GLOTTIS_ROI[0]))]

        if self._saturation is not None and self._saturation < 1:
            filters.append(core.images.filters.SaturationFilter(self._saturation))

        return filters

    def _update_pixmap(self):
        """
        Update the pixmap, i.e. image data, of the label
        """
        
        pixmap = QPixmap.fromImage(self._image.as_qimage(filters=self.get_filters()))
        self.setPixmap(pixmap)
    
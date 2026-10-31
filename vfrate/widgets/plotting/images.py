
from .base import BasePlotWidget
from ... import core


class ImagePlotWidget(BasePlotWidget):
    """
    Adapter widget for image based matplotlib plots with blitting support

    Blitting (= figure animation without full redrawing) is required
    to achieve sufficiently fast plotting for smooth animations
    """

    image: core.images.Image
    
    def __init__(self, image:core.images.Image, aspect='equal'):
        """
        Creates a new image plot showing the given image
        """

        self.image = image
        self.aspect = aspect
        self.grayscale = False

        super().__init__()

    def initialize(self):
        """
        Initializes the image plot with tight layout
        """

        super().initialize()
        
        self.figure.tight_layout(pad=0)
        self.axes.set_axis_off()
        
        self.axes.set_ylim(core.images.GLOTTIS_ROI[1,1], core.images.GLOTTIS_ROI[0,1])
        self.axes.set_xlim(core.images.GLOTTIS_ROI[0,0], core.images.GLOTTIS_ROI[1,0])
        
        # not adding axes_image to the blitting is faster for general usage
        self.axes_image = self.axes.imshow(self.image.as_array(grayscale=self.grayscale), aspect=self.aspect, cmap='gray' if self.grayscale else None)
        self.blit_manager.add_artist(self.axes_image)
        self.blit_manager.add_layer()
        self.reset()

    def reset(self):
        """
        Resets the plot
        """
        
        self.axes_image.set_cmap('gray' if self.grayscale else None)
        self.axes_image.set_data(self.image.as_array(grayscale=self.grayscale))
        
        # reset image layer and top layer
        self.blit_manager.reset(-1)

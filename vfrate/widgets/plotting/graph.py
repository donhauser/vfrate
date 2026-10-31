
from .base import BasePlotWidget


class SimpleGraphPlotWidget(BasePlotWidget):
    """
    Adapter widget for simple matplotlib graph plots with blitting support
    """

    def __init__(self):
        """
        Creates a simplegraph plot
        """

        super().__init__()

    def initialize(self):
        """
        Initializes the image plot with tight layout
        """

        super().initialize()
        
        self.figure.tight_layout(pad=0)
        self.axes.set_axis_off()

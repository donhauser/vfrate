
import matplotlib
matplotlib.use('Qt5Agg')

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from .blit import BlitManager

class BasePlotWidget(FigureCanvasQTAgg):
    """
    Adapter widget for matplotlib plots with blitting support

    Blitting (= figure animation without full redrawing) is required
    to achieve sufficiently fast plotting for smooth animations
    """

    def __init__(self, width=10, height=10, dpi=100):
        """
        Creates a new plot/figure with blitting
        """

        self.figure = Figure(figsize=(width, height), dpi=dpi, tight_layout=True)
        self.figure.patch.set_facecolor("None")
        
        self.axes = self.figure.subplots()

        super().__init__(self.figure)

        self.initialize()
    
    def initialize(self):
        """
        Initializes the plot
        """

        self.blit_manager = BlitManager(self.figure.canvas)
    
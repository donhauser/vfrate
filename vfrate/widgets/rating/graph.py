
from PySide6.QtWidgets import QLayout

import matplotlib.axes
import matplotlib.animation
from ..plotting.graph import SimpleGraphPlotWidget


class GraphPlotMixin:
    """
    Adds a graph plot to the rating widget
    """
    
    def initialize(self, layout : QLayout):
        """
        Initializes the widget by creating relevant labels, setting layout and linking events
        """

        super().initialize(layout)

        self.graph_plot = self.create_plot()
        
        self.setMaximumHeight(150) # smaller plot
        
        layout.addWidget(self.graph_plot)
        self.initialize_plot()
    
    def create_plot(self) -> SimpleGraphPlotWidget:
        """
        Creates an image plot widget
        """
        return SimpleGraphPlotWidget()
    
    def initialize_plot(self):
        """
        Initializes the image plot
        """

        self.graph_artists = self.draw_graph(self.graph_plot.axes)

        for artist in self.graph_artists.values():
            self.graph_plot.blit_manager.add_artist(artist)
    
    def draw_graph(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws the graph
        """
        return {}
    
    def repaint(self):
        """
        Repaints/updates the widget
        """

        self.graph_plot.blit_manager.reset()

        super().repaint()
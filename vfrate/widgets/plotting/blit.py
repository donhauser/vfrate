from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.patches import artist


class BlitManager:
    """
    Multiple layer based manager for matplotlib blitting
    """

    def __init__(self, canvas: FigureCanvasAgg):
        """
        Creates a multi-layer manager for blitting the given canvas
        """

        self.canvas = canvas
        self._background = []
        self._artists = [[]]

        canvas.mpl_connect("draw_event", self.on_draw)

    def on_draw(self, event):
        """
        Handles the draw event

        The stored backgrounds are withdrawn, each layer is redrawn 
        """

        if event.canvas != self.canvas:
            raise RuntimeError
        
        self._background = []
        self.draw()
        
    def draw(self):
        """
        Redraws the plot layer wise

        The most recent layer's snapshot (background) is restored if possible.
        The current state of the plot is stored after a layer (except the last one) was drawn
        """

        N = len(self._background)

        if N > 0:
            self.canvas.restore_region(self._background[-1])
        
        for layer in range(N-1, len(self._artists)):
            if layer < 0:
                continue
            
            if layer >= N:
                self._background.append(self.canvas.copy_from_bbox(self.canvas.figure.bbox))
            
            self._draw(layer)

    def _draw(self, layer):
        """
        Draws every artist belonging to the given layer
        """

        for a in self._artists[layer]:
            self.canvas.figure.draw_artist(a)

    def add_artist(self, artist: artist.Artist, layer=-1):
        """
        Adds an artist to the given layer
        """

        if artist.figure != self.canvas.figure:
            raise RuntimeError
        
        artist.set_animated(True)
        self._artists[layer].append(artist)
        
    def add_layer(self):
        """
        Adds a new layer to the blitting
        """
        self._artists.append([])

    def reset(self, layer:int = None):
        """
        Resets and redraws the plot, starting with the given layer

        If no layer is specified, only the last layer is redrawn
        """

        if layer is not None:
            self._background = self._background[:layer]

        self.draw()
        self.canvas.blit(self.canvas.figure.bbox)
        self.canvas.flush_events()
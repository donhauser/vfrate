
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout

import matplotlib.axes
import matplotlib.animation
import matplotlib.artist

import numpy as np

from .base import BaseImageRatingWidget
from ..slider import SliderMixin, BaseSliderRatingWidget
from ..graph import GraphPlotMixin
from .... import core
from .... import visualization

from PySide6 import QtCore
from PySide6.QtWidgets import QGroupBox


class FloatingLabel(QWidget):
    def __init__(self, widget : QWidget, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.widget = widget
        
    def show_above(self, box):
        # Move the dialog to the widget that called it
        point = self.widget.rect().topLeft()
        global_point = self.widget.mapToGlobal(point)

        w = 300#self.widget.width()#*2//3

        #self.resize(w, w)
        #self.move(global_point + QtCore.QPoint(self.widget.width()//2-w//2, -self.height()))
        self.move(global_point + QtCore.QPoint(0, -box.height()))

        self.show()  # Ensure the window is visible


class BaseAdjustableRatingWidget(SliderMixin, GraphPlotMixin, BaseImageRatingWidget):
    """
    Slider-adjustable rating widget

    The plot is animated based on the slider position
    """

    def __init__(self, **kwargs):
        """
        Creates a slider-adjustable rating widget
        """

        super().__init__(**kwargs)
        
        self._floating_label = FloatingLabel(self, self.parentWidget())

        layout = QHBoxLayout()

        layout.addWidget(self.image_plot)
        self._box = box = QGroupBox(self._floating_label)
        box.setStyleSheet("background-color: white;")
        #box.setFixedSize(300,300)
        box.setLayout(layout)

        self.slider_label.sliderPressed.connect(self.on_slider_press)
        self.slider_label.sliderReleased.connect(self.on_slider_release)

    def on_slider_press(self):
        self._box.setFixedSize(self.width(), self.width())
        self._floating_label.show_above(self._box)
        
    def on_slider_release(self):
        self._floating_label.hide()


class AdjustableGlottisRatingWidget(BaseAdjustableRatingWidget):
    """
    Slider-adjustable rating widget for glottis deflection animations

    The plot and the glottis preview is animated based on the slider position
    """

    glottis_deflection: visualization.deflection.BaseGlottisDeflection
    glottis_deflection_class = visualization.deflection.BaseGlottisDeflection
    
    frequency = 0.75
    default_value = 50

    def __init__(self, **kwargs):
        """
        Creates a slider-adjustable rating widget
        """

        self.glottis_deflection = self.glottis_deflection_class()

        super().__init__(**kwargs)
    
    @property
    def current_value(self):
        """
        Current state value of the widget
        """
        
        if self.state['value'] is None:
             # TODO rename
            return self.default_value
        
        return self.state['value']
    
    @property
    def tick(self) -> int:
        """
        Current tick (internal time counter) of the repaint timer 
        """
        return self.repaint_timer.tick

    @property
    def time(self) -> float:
        """
        Current animation time based on the repaint timer 
        """
        return self.tick*self.repaint_timeout*self.frequency/1000
    
    @property
    def plot_time_range(self):
        """
        Time range shown in the plot 
        """
        return np.arange(0, 7, 0.01)

    def draw(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws the glottis (an ellipse) into the given axes (for matplotlib blitting)
        """

        glottis = visualization.patches.ModifiedEllipsePatch((0,0), [0,0], 0, color='black', alpha=0.5)
        ax.add_artist(glottis)

        return {
            'glottis': glottis
        }
    
    def draw_graph(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws the deflection diagram (GAW) in the graph
        """

        t = self.plot_time_range
        
        self.update_glottis_deflection(self.current_value)
        right, left = np.vectorize(self.glottis_deflection)(t)

        gaw_r = ax.plot(t, right, color='gray')[0]
        gaw_l = ax.plot(t, left, color='gray')[0]
        
        return {
            'gaw_l': gaw_l,
            'gaw_r': gaw_r,
        }
    
    def update_glottis_deflection(self, value):
        """
        Updates the glottis deflection parameters based on value
        """
        raise NotImplementedError

    def repaint(self):
        """
        Repaints/updates the widget and the glottis animation by blitting
        """

        mid_x = self.image.width // 2
        mid_y = self.image.height // 2
        
        self.update_glottis_deflection(self.current_value)
        a, b = self.glottis_deflection(self.time, minimal_gap=0.05)
        
        self.artists['glottis'].set_height(self.image.vf_height//2*0.8)
        self.artists['glottis'].set_center((mid_x, mid_y))
        self.artists['glottis'].set_width([60*a, -60*b])
        self.artists['glottis'].set_visible(self.assessable)

        self.repaint_plot()

        super().repaint()


    def repaint_plot(self):
        """
        Repaints/updates the plot in the widget
        """

        t = self.plot_time_range
        
        right, left = np.vectorize(self.glottis_deflection)(t)

        self.graph_artists['gaw_r'].set_data(t, right)
        self.graph_artists['gaw_l'].set_data(t, left)

        if self.state['value'] is not None and self.assessable:
            self.graph_artists['gaw_r'].set_color(core.colors.primary)
            self.graph_artists['gaw_l'].set_color(core.colors.secondary)
        else:
            self.graph_artists['gaw_r'].set_color('gray')
            self.graph_artists['gaw_l'].set_color('gray')


class PhaseClosureWidget(AdjustableGlottisRatingWidget):
    """
    Slider-adjustable widget for rating the closed/open-phase duration of the vocal folds 

    The closing duration is animated based on the slider position
    """

    title = "Phase Closure Ratio"
    slider_captions = ["never open", "50/50", "always open"]
    description = "The ratio of closed/open-phase duration"

    default_value = 50
    
    glottis_deflection: visualization.deflection.ClosureGlottisDeflection
    glottis_deflection_class = visualization.deflection.ClosureGlottisDeflection

    def update_glottis_deflection(self, value):
        """
        Updates the glottis closure based on value
        """
        self.glottis_deflection.closure = 2*(value - 50)/100
    

class PhaseSymmetryWidget(AdjustableGlottisRatingWidget):
    """
    Slider-adjustable widget for rating the symetry of the vocal fold motion

    The phase (a)symmetry is animated based on the slider position
    """

    title = "Phase Symmetry"
    description = "Phase shift in the motion of the vocal folds"
    slider_captions = ["0°", "90°", "180°"]
    
    default_value = 50 # TODO this is equivalent to 90°
    
    glottis_deflection: visualization.deflection.PhaseGlottisDeflection
    glottis_deflection_class = visualization.deflection.PhaseGlottisDeflection

    def update_glottis_deflection(self, value):
        """
        Updates the phase of left vocal fold in the animation to the given value
        """
        self.glottis_deflection.phase_left = 0.5*value/100
    

class RegularityWidget(AdjustableGlottisRatingWidget):
    """
    Slider-adjustable widget for rating the overall video severity
    """

    title = "Periodic Regularity"
    description = "Regularity of the motion between cycles"
    slider_captions = ["irregular", "mixed", "regular"]

    glottis_deflection: visualization.deflection.RegularityGlottisDeflection
    glottis_deflection_class = visualization.deflection.RegularityGlottisDeflection

    def update_glottis_deflection(self, value):
        """
        Updates the regularity constant for the animation to the given value
        """
        self.glottis_deflection.regularity = (value/100)


class SeverityWidget(BaseSliderRatingWidget):
    """
    Slider-adjustable widget for rating the overall video severity
    """

    title = "Overall Health Impression"
    description = "Overall impression on the severeness of the vocal fold recording"
    slider_captions = ["unhealthy", "moderate", "healthy"]

    default_value = 50 
    

class VideoQualityWidget(BaseSliderRatingWidget):
    """
    Slider-adjustable widget for rating the overall video severity
    """

    title = "Technical Video Quality"
    description = "How good is the recording quality"
    slider_captions = ["bad", "moderate", "great"]

    default_value = 50 

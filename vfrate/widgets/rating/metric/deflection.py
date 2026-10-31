
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QMouseEvent
import matplotlib.patches

from .base import BaseImageRatingWidget

import matplotlib
import matplotlib.axes
import matplotlib.artist
import matplotlib.collections

from . import core


class BaseDeflectionRatingWidget(BaseImageRatingWidget):
    """
    Widget for rating deflection of a feature to the y-axis
    """

    def __init__(self, **kwargs):
        """
        Creates a deflection rating widget
        """
        super().__init__(**kwargs)
    
    @property
    def right_deflection(self) -> float:
        """
        Total right deflection of the currrent state in pixels
        """
        return self.image.absolute(self.state['right'], direction='right')

    @property
    def left_deflection(self) -> float:
        """
        Total left deflection of the currrent state in pixels
        """
        return self.image.absolute(self.state['left'], direction='left')
        
    def onmousepress_image(self, event : QMouseEvent):
        """
        Handles the mouse down / click event within the plot

        Dragging is indicated by setting the cursor a "horizontal double arrow"
        """

        super().onmousepress_image(event)

        QApplication.setOverrideCursor(Qt.CursorShape.SizeHorCursor)
        
    def onmouserelease_image(self, event : QMouseEvent):
        """
        Handles the mouse up event within the plot
        """

        super().onmouserelease_image(event)

        QApplication.restoreOverrideCursor()
    
    def draw(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws animated lines (left, right, hover-indicator) into the given axes (for matplotlib blitting)
        """
        
        left_line = ax.axvline(0, color='black', alpha=0.5, linewidth=0.75)
        right_line = ax.axvline(0, color='black', alpha=0.5, linewidth=0.75)
        indicator_line = ax.axvline(0, color='black', linestyle=':', alpha=0.5)

        left_line.set_visible(False)
        right_line.set_visible(False)
        indicator_line.set_visible(False)

        return {
            'left_line': left_line,
            'right_line': right_line,
            'indicator_line': indicator_line
        }

    def compute_state(self):
        """
        (Re)-computes the deflection state/line position (left, right)
        """

        if not (self.click_position or self.mouse_position and self.mouse_buttons != Qt.MouseButton.NoButton):
            return

        if self.click_position:
            self.click_side = self.image.side(self.click_position.x)

        if pos := (self.click_position or self.mouse_position):

            x = self.image.clip_to_bounds(pos.x, side=self.click_side)

            self.state[self.click_side] = self.image.relative(x, direction=self.click_side)
    
    def repaint(self):
        """
        Repaints/updates the widget and the line position by blitting
        """

        if 'right' in self.state and self.assessable:
            self.artists['right_line'].set_xdata([self.right_deflection])
            
        if 'left' in self.state and self.assessable:
            self.artists['left_line'].set_xdata([self.left_deflection])
        
        if (pos := self.click_position or self.mouse_position) and self.mouse_buttons == Qt.MouseButton.NoButton:
            self.artists['indicator_line'].set_xdata([self.image.clip_to_bounds(pos.x)])
        
        self.artists['left_line'].set_visible(self.assessable and 'left' in self.state)
        self.artists['right_line'].set_visible(self.assessable and 'right' in self.state)
        self.artists['indicator_line'].set_visible(self.assessable and pos and self.mouse_buttons == Qt.MouseButton.NoButton)
        
        super().repaint()

    def get_details_for_title(self):
        """
        Gives details on the current state
        
        The resulting string is used appended to the declared widget title
        """

        if 'right' in self.state:
            right_text = f"{self.state['right']*100:.0f}%"
        else:
            right_text = '---'
            
        if 'left' in self.state:
            left_text = f"{self.state['left']*100:.0f}%"
        else:
            left_text = '---'
        
        return f"right: {right_text}  left: {left_text}"


class AmplitudeRatingWidget(BaseDeflectionRatingWidget):
    """
    Widget for rating the vocal fold amplitude (deflection to the y-axis)
    """

    title = "Maximum Amplitude"
    description = 'Lateral deflection in open glottis state'
    
    def draw(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws animated lines and an ellipse as glottis indicator into the given axes (for matplotlib blitting)
        """

        glottis = matplotlib.collections.PatchCollection([], color="black", alpha=0.5)
        
        ax.add_artist(glottis)

        return {
            'glottis': glottis,
        } | super().draw(ax)

    def repaint(self):
        """
        Repaints/updates the widget, the line position and glottis ellipse by blitting
        """

        if 'left' in self.state or 'right' in self.state:

            h = self.image.vf_height//2*0.95
            w_l = self.image.vf_bounds['left'] - self.image.center[0]
            w_r = self.image.vf_bounds['right'] - self.image.center[0]

            contours = core.math.ContourCollection(self.image.glottis_contours, self.image.width//2, self.image.height//2)
            points = contours.blend_to_ellipse(self.state.get('left', 0), self.state.get('right', 0), h, w_l, w_r)
            glottis = matplotlib.patches.Polygon(points)

            self.artists['glottis'].set_paths([glottis])
            self.artists['glottis'].set_visible(self.assessable)
        else:
            self.artists['glottis'].set_visible(False)
        
        super().repaint()


class MucosalWaveRatingWidget(BaseDeflectionRatingWidget):
    """
    Widget for rating the mucosal wave (deflection to the y-axis)
    """

    title = "Mucosal Wave"
    description = "Outer-most movement of the mucosal wave"
    
    def draw(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws animated lines and an ellipse as glottis indicator into the given axes (for matplotlib blitting)
        """

        mucosal_wave = matplotlib.collections.PatchCollection([], color="white", alpha=0.5)
        
        ax.add_artist(mucosal_wave)

        return {
            'mucosal_wave': mucosal_wave,
        } | super().draw(ax)

    def repaint(self):
        """
        Repaints/updates the widget, the line position and glottis ellipse by blitting
        """

        if 'left' in self.state or 'right' in self.state:

            h = self.image.vf_height//2*0.8 #*0.95
            w = self.image.vf_bounds['left'] - self.image.center[0]

            contours = core.math.ContourCollection(self.image.glottis_contours, self.image.width//2, self.image.height//2)
            points_left = contours.blend_outer_left_mid(self.state.get('left', 0), self.image.vf_contour, h, w)
            points_right = contours.blend_outer_right_mid(self.state.get('right', 0), self.image.vf_contour, h, w)
            wave_left = matplotlib.patches.Polygon(points_left)
            wave_right = matplotlib.patches.Polygon(points_right)

            self.artists['mucosal_wave'].set_paths([wave_left, wave_right])
            self.artists['mucosal_wave'].set_visible(self.assessable)
        else:
            self.artists['mucosal_wave'].set_visible(False)
        
        super().repaint()
    
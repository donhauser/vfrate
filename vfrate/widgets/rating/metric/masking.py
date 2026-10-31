
from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import QSizePolicy, QLayout, QToolButton, QToolBar, QWidget

import matplotlib
import matplotlib.axes
import matplotlib.artist
import matplotlib.path
import matplotlib.patches
import matplotlib.collections

import matplotlib.pyplot as plt
import numpy as np

import itertools

import cv2

import qtawesome as qta
import scipy.signal

from typing import Literal

from .... import core
from .base import BaseImageRatingWidget


class BaseMaskedRatingWidget(BaseImageRatingWidget):
    """
    Widget for rating vocal folds/glottis specific particularities utilizing the VF mask
    """

    state : core.base.OptionalState

    def initialize(self, layout : QLayout):
        """
        Initializes the widget by creating relevant labels, setting layout and linking events
        """

        super().initialize(layout)

        self.setMinimumHeight(230) # 280 # TODO remove
        self.setMaximumHeight(230) # layout fix

        bar = QToolBar()
        bar.setIconSize(QSize(15, 15))

        clear_btn = QToolButton()
        clear_btn.setText("Clear")
        clear_btn.setIcon(qta.icon("fa5.trash-alt"))
        clear_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        clear_btn.clicked.connect(self.reset)
        
        self.not_present_btn = QToolButton()
        self.not_present_btn.setText("Not present")
        self.not_present_btn.setIcon(qta.icon("fa5.minus-square"))
        self.not_present_btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.not_present_btn.clicked.connect(self.on_non_present_select)
        self.not_present_btn.setCheckable(True)

        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        bar.addWidget(clear_btn)
        bar.addWidget(spacer)
        bar.addWidget(self.not_present_btn)
        layout.addWidget(bar)
    
    def on_non_present_select(self, value):
        self.state.present = not value
        self.mouse_enabled = not value
    
    def draw(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws a transculent masking image and mouse indicator into the given axes (for matplotlib blitting)
        """
        
        contour = matplotlib.patches.Polygon(np.zeros((0, 2)), edgecolor='green', facecolor='None')
        contour.set_visible(False)

        ax.add_artist(contour)
        
        return super().draw(ax) | {
            'contour': contour,
        }
    
    def repaint(self):
        """
        Repaints/updates the widget and mask by blitting
        """
        
        self.artists['contour'].set_xy(self.image.vf_contour)
        self.artists['contour'].set_visible(self.assessable and not self.state.present)

        for key in self.artists:
            if key != 'contour':
                visible = self.artists[key].get_visible()
                self.artists[key].set_visible(visible and self.state.present)
        
        super().repaint()
    
    # TODO reset not present button if required, mouse_enabled=??
    def reset(self, *, state: core.base.OptionalState = None):
        if state:
            self.mouse_enabled = state.present
            self.not_present_btn.setChecked(not state.present)
        else:
            self.mouse_enabled = True
            self.not_present_btn.setChecked(False)

        super().reset(state=state)


class NonVibratingRatingWidget(BaseMaskedRatingWidget):
    """
    Widget for masked based marking of non-vibrating VF positions
    """

    title = "Non-Vibrating Positions"
    description = "Stiff and non-vibrating tissue"

    state_class = core.states.LeftRightInpaintState
    state: core.states.LeftRightInpaintState

    def __init__(self, **kwargs):
        """
        Creates a widget for marking of non-vibrating VF positions
        """

        super().__init__(**kwargs)

    def draw(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws a transculent masking image and mouse indicator into the given axes (for matplotlib blitting)
        """
        
        # indicate drawing region on mouse-over
        circle = plt.Circle((0,0), core.DEFAULT_BRUSH_SIZE, color="black", fill=False, alpha=0.5)
        circle.set_visible(False)

        right = matplotlib.collections.PatchCollection([], color="red", alpha=0.5)
        left = matplotlib.collections.PatchCollection([], color="blue", alpha=0.5)
        
        ax.add_artist(circle)
        ax.add_artist(right)
        ax.add_artist(left)

        return super().draw(ax) | {
            'circle': circle,
            'right': right,
            'left': left,
        }

    
    def compute_state(self):
        """
        (Re)-computes the mask indicating non-vibrant locations
        """

        pos = (self.click_position or self.mouse_position)
        
        if (self.click_position or self.mouse_position and self.mouse_buttons):

            mid_x = self.image.width // 2

            x = int(pos.x)
            y = int(pos.y)

            p = [x, y]
            
            if self.image.mask_contains(np.array(p), -core.DEFAULT_BRUSH_SIZE/2*3.5): # this is weird, just using the radius should be fine

                if x < mid_x:
                    # Note: append does not trigger state changed!
                    self.state['right'] = self.state['right'] + [p]
                
                if x > mid_x:
                    # Note: append does not trigger state changed!
                    self.state['left'] = self.state['left'] + [p]
    
    
    def repaint(self):
        """
        Repaints/updates the widget and mask by blitting
        """

        pos = (self.click_position or self.mouse_position)
        
        if pos:
            self.artists['circle'].set_center(pos)

        self.artists['circle'].set_visible(self.assessable and pos is not None)

        for side in ['left', 'right']:
            # TODO use caching
            # TODO pass brush size??
            contours = core.math.find_contours(self.image.compute_inpaint(self.state[side], side))

            polygons = [matplotlib.patches.Polygon(x) for x in contours]

            self.artists[side].set_paths(polygons)
            self.artists[side].set_visible(self.assessable)
        
        super().repaint()
    
    def get_details_for_title(self):
        """
        Gives details on the current state
        
        The resulting string is used appended to the declared widget title
        """

        right_area = self.image.compute_inpaint_fraction(self.state['right'], 'right')
        left_area = self.image.compute_inpaint_fraction(self.state['left'], 'left')

        return f"right: {right_area*100:.0f}%  left: {left_area*100:.0f}%"


class SupraglottisRatingWidget(BaseMaskedRatingWidget):
    """
    Widget for masked based marking of supraglottic activity
    """

    title = "Supraglottis"
    description = "Narrowed positions in the supraglottal region"
    
    state_class = core.states.OptionalState
    state: core.states.OptionalState

    def __init__(self, **kwargs):
        """
        Creates a widget for marking supraglottic activity
        """
        
        super().__init__(**kwargs)
        
        self.transform_image = self.image.image.as_array()
        # crop out vocal folds
        self.transform_image[:,:,-1] *= self.image.image_mask.as_array()[:,:,-1] < 128

        self.alpha_points = self.image.image.alpha_based_contours()[0]
    

    @property
    def adjustable_points(self):
        return np.array([self.image.to_absolute_point(1, direction) for direction in core.DIRECTIONS])

    @property
    def modified_points(self):
        """
        Positions of the adjustable points under consideration of modifications in the state
        """
        
        return np.array([self.image.to_absolute_point(self.state.get(direction, 1), direction) for direction in core.DIRECTIONS])
        
    
    def draw(self, ax : matplotlib.axes.Axes) -> dict[str, matplotlib.artist.Artist]:
        """
        Pre-draws a transculent masking image and mouse indicator into the given axes (for matplotlib blitting)
        """
        
        supra = ax.imshow(np.zeros_like(self.image.image.as_array()), aspect='equal')
        supra.set_visible(False)

        knots = ax.scatter([], [], color='red')
        knots.set_visible(False)

        col = matplotlib.collections.PatchCollection([], color="red", alpha=0.5)
        
        ax.add_artist(col)
        
        # indicate drawing region on mouse-over
        circle = plt.Circle((0,0), 25, color="black", fill=False, alpha=0.5)
        circle.set_visible(False)
        
        ax.add_artist(circle)

        return super().draw(ax) | {
            'supra': supra,
            'knots': knots,
            'poly': col,
            'circle': circle,
        }
    
    def compute_state(self):
        """
        (Re)-computes the mask indicating supraglottic activity
        """

        pos = self.click_position or self.mouse_position
        
        if (self.click_position or self.mouse_position and self.mouse_buttons != Qt.MouseButton.NoButton):
            p = np.array([pos.x,pos.y])

            distance = ((self.modified_points - p)**2).sum(axis=1)

            direction = core.DIRECTIONS[np.argmin(distance)]
            value = self.image.from_relative_point(self.image.get_closest_mask_point(p), direction)
            self.state[direction] = max(value, 0)
    
    def repaint(self):
        """
        Repaints/updates the widget and mask by blitting
        """
        
        self.artists['knots'].set_figure(self.image_plot.figure)
        
        left = self.state.get('left', 1)
        right = self.state.get('right', 1)
        posterior = self.state.get('posterior', 1)
        anterior = self.state.get('anterior', 1)

        vf_contour = core.math.centered_scaling(self.image.vf_contour, self.image.center, right, left, posterior, anterior)

        # since drawing the projection is slow, this is only done occationally
        if self.click_position is None and self.mouse_buttons == Qt.MouseButton.NoButton and (not hasattr(self, '_mod') or not np.array_equal(self.modified_points, self._mod)):
            outer_contour = core.math.centered_limited_scaling(self.image.outer_contour, self.image.center, 1, 1, anterior, posterior, self.image.vf_bounds['anterior'], self.image.vf_bounds['posterior'])

            pre = np.vstack([self.adjustable_points, self.image.vf_contour, self.image.outer_contour, self.alpha_points])
            post = np.vstack([self.modified_points, vf_contour, outer_contour, self.alpha_points])

            transformed = core.math.projection(self.transform_image, pre, post, method='linear')
            self.artists['supra'].set_data(transformed)
            self._mod = self.modified_points.copy()

        self.artists['supra'].set_visible(not self.get_grayscale()) # this includes assessable

        self.artists['knots'].set_offsets(self.modified_points)
        self.artists['knots'].set_visible(not self.get_grayscale())

        tmp = np.vstack([vf_contour, self.image.vf_contour[::-1]])
        poly = matplotlib.patches.Polygon(tmp)

        self.artists['poly'].set_paths([poly])
        self.artists['poly'].set_visible(not self.get_grayscale())

        if pos := self.click_position or self.mouse_position:
            self.artists['circle'].set_center(pos)

        self.artists['circle'].set_visible(self.assessable and pos is not None)
        
        super().repaint()

    def get_details_for_title(self):
        """
        Gives details on the current state
        
        The resulting string is used appended to the declared widget title
        """

        delta_x = 1 - (self.state.get('left', 1) + self.state.get('right', 1)) / 2
        delta_y = 1 - (self.state.get('anterior', 1) + self.state.get('posterior', 1)) / 2

        return f"Lateral: {delta_x*100:.0f}% / Long.: {delta_y*100:.0f}%"
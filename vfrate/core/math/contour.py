
import numpy as np
import scipy.interpolate

from typing import Literal

from .masking import fill_mask


def ellipse(y, w, h):
    """
    Functional equation for an ellipse 
    """
    return np.nan_to_num(w*np.cos(np.arcsin(y/h)), nan=0)


def centered_scaling(contour, center, left=1, right=1, bottom=1, top=1):
    """
    Scaling using the center of a figure as "positive combination basis"
    """
    
    x_rel = contour[:, 0] - center[0]
    x_scaled = left*x_rel*(x_rel<0) + right*x_rel*(x_rel>0) + center[0]

    y_rel = contour[:, 1] - center[1]
    y_scaled = top*y_rel*(y_rel>0) + bottom*y_rel*(y_rel<0) + center[1]

    return np.vstack([
        x_scaled,
        y_scaled
    ]).T

def centered_limited_scaling(contour: np.ndarray, center: np.ndarray, left=1, right=1, top=1, bottom=1, lim_top=np.inf, lim_bottom=-np.inf):
    """
    Scaling using the center of a figure as "positive combination basis"
    """
    
    x_rel = contour[:, 0] - center[0]
    x_scaled = left*x_rel*(x_rel<0) + right*x_rel*(x_rel>0) + center[0]

    y_rel = contour[:, 1] - center[1]

    a = np.minimum(y_rel, lim_top - center[1])
    y_top = top*a + (y_rel - a)

    a = np.maximum(y_rel, lim_bottom - center[1])
    y_bottom = bottom*a + (y_rel - a)

    y_scaled = y_top*(y_rel>0) + y_bottom*(y_rel<0) + center[1]

    return np.vstack([
        x_scaled,
        y_scaled
    ]).T


# TODO use np.diff on x-values to find intersecting lines

# TODO not 100% optimal
def get_right_contour(contour):
    i_max = contour.argmax(axis=0)[1]

    return contour[i_max:]

# TODO not 100% optimal
def get_left_contour(contour):
    i_max = contour.argmax(axis=0)[1]

    return contour[:i_max]


class ContourCollection:
    """
    Utility class for contour based calculations
    """

    def __init__(self, contours, mid_x, mid_y):
        """
        Create an overall contour from the given subcontours/polygons
        """

        self.contours = contours
        self.mid_x = mid_x
        self.mid_y = mid_y

    def _interpolate_left_func(self, contour):
        """
        Interpolation function for the left deflection of the given contour
        """
        
        pts = get_left_contour(contour)

        return scipy.interpolate.interp1d(pts[:,1], pts[:,0] - self.mid_x, fill_value=0, bounds_error=False)
    
    def interpolate_left_func(self):
        """
        Interpolation function for the left deflection
        """

        functions = [self._interpolate_left_func(contour) for contour in self.contours]

        if not functions:
            return lambda x: np.zeros_like(x)

        return lambda x: np.sum([f(x) for f in functions], axis=0)
    
    def _interpolate_right_func(self, contour):
        """
        Interpolation function for the left deflection of the given contour
        """
        
        pts = get_right_contour(contour)

        return scipy.interpolate.interp1d(pts[:,1], pts[:,0] - self.mid_x, fill_value=0, bounds_error=False)
    
    def interpolate_right_func(self):
        """
        Interpolation function for the left deflection
        """

        functions = [self._interpolate_right_func(contour) for contour in self.contours]

        if not functions:
            return lambda x: np.zeros_like(x)

        return lambda x: np.sum([f(x) for f in functions], axis=0)

    def blend_to_ellipse(self, alpha_l, alpha_r, height, width_l, width_r, step=10):
        """
        Blend over the contour to an ellipse of the given weight and height

        alpha speficies the amount of the mixing
        """

        f_l = self.interpolate_right_func()
        f_r = self.interpolate_left_func()

        y = np.arange(self.mid_y-height, self.mid_y+height, step)

        x_l = (1-alpha_l)*f_l(y) + alpha_l*ellipse(y-self.mid_y, width_l, height)
        x_r = (1-alpha_r)*f_r(y) + alpha_r*ellipse(y-self.mid_y, width_r, height)

        return np.vstack([
            np.concatenate([x_l,x_r[::-1]]) + self.mid_x,
            np.concatenate([y, y[::-1]])
        ]).T
    
    
    def blend_outer_left_mid(self, alpha, contour, height, width, step=10, radius = 0.03):

        f = self.interpolate_right_func()
        f2 = self._interpolate_right_func(contour)

        y = np.arange(self.mid_y-height, self.mid_y+height, step)

        dx = (1-alpha)*f(y) + alpha*f2(y)

        x_l = dx + radius
        x_r = dx - radius

        return np.vstack([
            np.concatenate([x_l,x_r[::-1]]) + self.mid_x,
            np.concatenate([y, y[::-1]])
        ]).T

    def blend_outer_right_mid(self, alpha, contour, height, width, step=10, radius = 0.03):
        
        f = self.interpolate_left_func()
        f2 = self._interpolate_left_func(contour)

        y = np.arange(self.mid_y-height, self.mid_y+height, step)

        dx = (1-alpha)*f(y) + alpha*f2(y)

        x_l = dx + radius
        x_r = dx - radius

        return np.vstack([
            np.concatenate([x_l,x_r[::-1]]) + self.mid_x,
            np.concatenate([y, y[::-1]])
        ]).T
    
    def outer_mask(self, size, outer_contour, side:Literal["left", "right"]):
        mask = np.zeros(size, dtype=bool)

        for contour in self.contours:
            match(side):
                case 'left':
                    points = np.concat([get_right_contour(contour), get_right_contour(outer_contour)[::-1]])
                case 'right':
                    points = np.concat([get_left_contour(outer_contour), get_left_contour(contour)[::-1]])
                case _:
                    raise ValueError("Side must be either 'left' or 'right'")

            mask |= fill_mask(size, points)
        
        return mask

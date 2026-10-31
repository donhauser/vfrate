
import matplotlib.patches
import numpy as np


class ModifiedEllipsePatch(matplotlib.patches.Polygon):
    """
    Matplotlib aritst for drawing a generalized ellipse with two widths 
    """

    def __init__(self, center, width, height, resolution=50, **kwargs):

        self.center = center
        self.width = width
        self.height = height
        self.resolution = resolution

        super().__init__(self.points, closed=True, **kwargs)

    @property
    def points(self):
        """
        Points of the (polygonal) shape
        """
        theta = np.linspace(0, 2*np.pi, self.resolution*2) + np.pi/2

        w = np.hstack([np.repeat(self.width[0], self.resolution), np.repeat(self.width[1], self.resolution)])

        x = w*np.cos(theta) + self.center[0]
        y = self.height*np.sin(theta) + self.center[1]

        return np.vstack((x,y)).T

    def set_center(self, center):
        """
        Set the center of the modified ellipse
        """
        self.center = center
        self.set_xy(self.points)
        
    def set_width(self, width):
        """
        Set the deflections of the generalized ellipse along negative and positive x-direction
        """
        self.width = width
        self.set_xy(self.points)
        
    def set_height(self, height):
        """
        Set the deflection of the generalized ellipse in y-direction
        """
        self.height = height
        self.set_xy(self.points)

    def set_resolution(self, resolution):
        """
        Set the resolution of the two half-ellipses
        """
        self.resolution = resolution
        self.set_xy(self.points)
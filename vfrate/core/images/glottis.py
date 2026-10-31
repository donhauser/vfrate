
import numpy as np
import matplotlib.path

from . import Image, GLOTTAL_CLOSURE, GLOTTAL_CLOSURE_MASKS, GLOTTIS_IMAGE_MASK, EPIGLOTTIS_AND_ARY_IMAGE_MASK
from ... import core

from typing import Literal


class GlottisImage:

    def __init__(self, closure: str):
        self._glottal_closure: str = closure

        # TODO shape property
        self._shape = self.image.as_array().shape
        
        self.vf_contour = self.image_mask.alpha_based_contours()[0]
        self.outer_contour = self.outer_mask.alpha_based_contours()[0]
        try:
            self.glottis_contours = self.glottis_mask.alpha_based_contours()
        except KeyError:
            self.glottis_contours = []

    @property
    def shape(self):
        return self._shape
    
    @property
    def width(self) -> int:
        return self._shape[1]
    
    @property
    def height(self) -> int:
        return self._shape[0]
    
    @property
    def center(self) -> np.ndarray:
        return np.array((self.width, self.height)) // 2

    def relative(self, x, direction):
        match direction:
            case 'right' | 'left':
                return (x - self.center[0])/(self.vf_bounds[direction] - self.center[0])
            case 'posterior' | 'anterior':
                return (x - self.center[1])/(self.vf_bounds[direction] - self.center[1])
            case _:
                raise ValueError("Unknown direction")
    
    def absolute(self, x, direction):
        match direction:
            case 'right' | 'left':
                return x*(self.vf_bounds[direction] - self.center[0]) + self.center[0]
            case 'posterior' | 'anterior':
                return x*(self.vf_bounds[direction] - self.center[1]) + self.center[1]
            case _:
                raise ValueError("Unknown direction")
    
    
    def from_relative_point(self, x, direction):

        match direction:
            case 'right' | 'left':
                return self.relative(x, direction)[0]
            case 'posterior' | 'anterior':
                return self.relative(x, direction)[1]
            case _:
                raise ValueError("Unknown direction")
    
    def to_absolute_point(self, x, direction):

        match direction:
            case 'right' | 'left':
                return np.array([self.absolute(x, direction), self.center[1]])
            case 'posterior' | 'anterior':
                return np.array([self.center[0], self.absolute(x, direction)])
            case _:
                raise ValueError("Unknown direction")
    
    def side(self, x: float) -> Literal['left', 'right']:
        return 'left' if x > self.center[0] else 'right'
    
    def clip_to_bounds(self, x, side: Literal['left', 'right']=None, axis=0):
        mid_x = self.center[0]

        x = max(x, (mid_x if side == 'left' else self.vf_bounds['right']))
        x = min(x, (mid_x if side == 'right' else self.vf_bounds['left']))

        return x
        
    @property
    def image(self) -> Image:
        """
        Image that is used as background for the plot
        """

        return GLOTTAL_CLOSURE[self._glottal_closure]
    
    @property
    def image_mask(self) -> Image:
        """
        Corresponding mask to the image indicating the vocal folds 
        """
        return GLOTTIS_IMAGE_MASK
    
    @property
    def glottis_mask(self) -> Image:
        """
        Corresponding mask to the image indicating the glottis 
        """
        return GLOTTAL_CLOSURE_MASKS[self._glottal_closure]
    
    @property
    def outer_mask(self) -> Image:
        """
        Corresponding mask to the image indicating the epiglottis and arytenoids
        """
        return EPIGLOTTIS_AND_ARY_IMAGE_MASK
    
    @property
    def vf_bounds(self) -> dict[str, int]:
        """
        Computes the bounds of the masked vocal folds
        """

        low = self.vf_contour.min(axis=0)
        high = self.vf_contour.max(axis=0)

        return {
            'left': high[0],
            'right': low[0],
            'anterior': high[1],
            'posterior': low[1],
        }

    @property
    def vf_dimensions(self):
        bounds = self.vf_bounds

        return {
            'left': np.array([bounds['left'] - self.center[0], 0]),
            'right': np.array([bounds['right'] - self.center[0], 0]),
            'posterior': np.array([0, bounds['posterior'] - self.center[1]]),
            'anterior': np.array([0, bounds['anterior'] - self.center[1]]),
        }
    
    @property
    def vf_height(self):
        return self.vf_bounds['anterior'] - self.vf_bounds['posterior']
    
    def compute_vf_mask(self, side: Literal['left', 'right'] = None):

        if self.glottis_contours:
            contours = core.math.ContourCollection(self.glottis_contours, self.width//2, self.height//2)

            mask = contours.outer_mask(self.image_mask.as_array().shape[:2], self.vf_contour, side=side)
        else:
            mask = self.image_mask.as_array()[:,:,-1] > 128

        if side is None:
            return mask

        return core.math.restrict_halfplane(mask, side)
    
    def compute_inpaint(self, points: np.ndarray, side: Literal['left', 'right'], brush_size=core.definitions.DEFAULT_BRUSH_SIZE):
        """
        Computes the user inpaint mask for the right and left vocal folds
        """

        mask = self.compute_vf_mask(side)
        
        return core.math.masked_inpaint(mask, points, brush_size)
    
    def compute_inpaint_fraction(self, points: np.ndarray, side, brush_size=core.definitions.DEFAULT_BRUSH_SIZE):
        return (self.compute_inpaint(points, side, brush_size=brush_size) > 0).sum() / self.compute_vf_mask(side).sum()
    
    def mask_contains(self, point: np.ndarray, radius: float = 0):
        return matplotlib.path.Path(self.vf_contour, closed=True).contains_point(point, radius=radius)
    
    def get_closest_mask_point(self, point: np.ndarray):
        if self.mask_contains(point):
            return point
        
        tmp = ((self.vf_contour - point)**2).sum(axis=1)
        
        return self.vf_contour[np.argmin(tmp)]


_cached_images:dict[str, GlottisImage] = {}


def get_glottis_image(closure: str):
    if not closure in core.GLOTTAL_CLOSURE_NAMES:
        raise ValueError(f"Unknown glottal closure kind '{closure}'")

    if closure in _cached_images:
        return _cached_images[closure]
    
    image = _cached_images[closure] = GlottisImage(closure)
    return image
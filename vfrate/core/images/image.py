
from pathlib import Path

import cv2

import numpy as np
from PIL import Image as PillowImage

from .. import utils
from ..math import find_contours
from ..definitions import RESOURCES_DIR
from .filters import BaseImageFilter


class Image:
    """
    Image wrapper class to ease interaction with pyqt and pillow 
    """

    def __init__(self, path: str | Path):
        """
        Loads the image from the given path
        """
        self.path = path
        self.image = PillowImage.open(path)

    @classmethod
    def from_resource(cls, filename: str):
        """
        Load the image with the given filename from the resource directory 
        """

        return cls(RESOURCES_DIR  / filename)
    
    @classmethod
    def from_resources(cls, pattern: str):
        """
        Loads every image matching the given pattern from the resource directory 
        """

        images = {}

        for path in RESOURCES_DIR.glob(pattern):
            name = path.name.rsplit(".")[0]
            images[name] = cls(path)

        return images

    def as_array(self, grayscale: bool = False, filters: list[BaseImageFilter]=[]):
        """
        Converts the image into an array
        """

        img = np.asarray(self.image).copy()

        for filter in filters:
            img = filter(img)

        if grayscale:
            if img.shape[2] == 4:
                gray_image = np.dstack([np.repeat(img[:,:,:3].mean(axis=2, keepdims=True), 3, axis=2), img[:,:,3:4]])
                return np.array(gray_image, np.uint8)

            return np.array(img.mean(axis=2, keepdims=True), np.uint8)

        return np.array(img, np.uint8)
    
    def as_qimage(self, **kwargs):
        """
        Creates a QImage from the image
        """
        return utils.array_to_qimage(self.as_array(**kwargs))
    
    def alpha_based_contours(self, threshold=128):
        """
        Use the alpha channel to determine the contours of the image
        """

        return find_contours(self.as_array()[:,:,-1], threshold=threshold)


GLOTTIS_ROI = np.array([(600, 200), (1300, 900)])

# Default glottis image
GLOTTIS_IMAGE = Image.from_resource('glottis_full.png')
# Vocal fold mask for the default glottis image
GLOTTIS_IMAGE_MASK = Image.from_resource('glottis_full_mask.png')

# Mask indicating the Epiglottis and Artytenoids
EPIGLOTTIS_AND_ARY_IMAGE_MASK = Image.from_resource('glottis_epi_mask.png')

# Images showing different kinds of glottal closure
GLOTTAL_CLOSURE = Image.from_resources('closure/*.png')
GLOTTAL_CLOSURE_MASKS = Image.from_resources('closure_masks/*.png')
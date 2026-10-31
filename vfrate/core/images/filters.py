import numpy as np

class BaseImageFilter:
    """
    Abstract filter that can be applied to an array/image
    """

    def apply(self, image : np.ndarray) -> np.ndarray:
        """
        Applies the filter to the given image
        """

        raise NotImplementedError()

    def __call__(self, image : np.ndarray) -> np.ndarray:
        """
        Applies the filter to the given image
        """

        return self.apply(image)


class SaturationFilter(BaseImageFilter):
    """
    Filter for adjust the saturation of an image
    """

    def __init__(self, saturation):
        if saturation < 0 or saturation > 1:
            raise ValueError("Saturation must be between 0 and 1")

        self._saturation = saturation
    
    def apply(self, image : np.ndarray):
        """
        Applies the saturation filter to the image 
        """

        if image.ndim == 2: # grayscale image
            return image
        
        if image.shape[2] == 4:
            gray_image = np.dstack([np.repeat(image[:,:,:3].mean(axis=2, keepdims=True), 3, axis=2), image[:,:,3:4]])
        else:
            gray_image = image.mean(axis=2, keepdims=True)

        return self._saturation * image + (1-self._saturation) * gray_image


class CropFilter(BaseImageFilter):
    """
    Filter for cropping an image
    """

    def __init__(self, x, y, width, height):
        
        self._x = slice(x, x + width)
        self._y = slice(y, y + height)
    
    def apply(self, image : np.ndarray):
        """
        Crops the image by slicing
        """

        return image[self._y, self._x]

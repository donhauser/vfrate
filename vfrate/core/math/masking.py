
import cv2
import numpy as np

from typing import Literal


def masked_inpaint(mask:np.ndarray, points:np.ndarray, brush_size: int, value:int = 255, dtype=np.uint8) -> np.ndarray:
    """
    Computes an inpaint with the given brush size, constraint by the given mush
    """

    inpaint = np.zeros_like(mask, dtype=dtype)
    
    for p in points:
        inpaint = cv2.circle(inpaint, np.array(p), brush_size, value, cv2.FILLED)
    
    inpaint *= mask > 0

    return inpaint


def restrict_halfplane(mask: np.ndarray, side: Literal['left', 'right']) -> np.ndarray:
    """
    Keep only the given site of the mask
    
    Zeros out the opposite side's half plane in the second dimension
    """

    mid_x = mask.shape[1] // 2

    match side:
        case 'right':
            mask[:, mid_x:] = 0
        case 'left':
            mask[:, :mid_x] = 0
        case _:
            raise ValueError("Side must be either 'left' or 'right'")

    return mask


def fill_mask(size: tuple, contours: list[np.ndarray] | np.ndarray) -> np.ndarray:
    """
    Fill the given contours to obtain a binary mask of the given size
    """
    
    img = np.zeros(size, dtype=np.uint8)

    if not isinstance(contours, list):
        contours = [contours]

    return cv2.fillPoly(img, contours, 255).astype(np.uint8) > 0


def find_contours(image: np.ndarray, threshold=128):
    
    assert image.ndim == 2

    contours, _ = cv2.findContours((image > threshold).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    return [contour[:, 0, :] for contour in contours]
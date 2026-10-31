
import numpy as np

from PySide6.QtCore import QSettings
from PySide6.QtGui import QImage

def array_to_qimage(array: np.ndarray) -> QImage:
    """Convert a NumPy array to a QImage."""

    if array.ndim == 2:  # Grayscale image
        return QImage(array.data, array.shape[1], array.shape[0], array.strides[0], QImage.Format.Format_Grayscale8)
    
    if array.ndim == 3:  # Color image

        if array.shape[2] == 3: # RGB
            return QImage(array.data, array.shape[1], array.shape[0], array.strides[0], QImage.Format.Format_RGB888)
        
        if array.shape[2] == 4: # RGBA
            return QImage(array.data, array.shape[1], array.shape[0], array.strides[0], QImage.Format.Format_RGBA8888)
        
    raise ValueError("Unsupported array shape for conversion to QImage.")

def application_settings():
    """
    Default settings object for the QT application
    """
    return QSettings('UKER', 'VFrate')

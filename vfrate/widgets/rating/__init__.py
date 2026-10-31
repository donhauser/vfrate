from .base import *
from .slider import *
from .grid import *
from .nominal import *
from .metric import *


RATING_WIDGET_MAP : dict[str, BaseRatingWidget] = {
    'closure': GlottalClosureSelectionWidget,
    'amplitude': AmplitudeRatingWidget,
    'wave': MucosalWaveRatingWidget,
    'vibrations': NonVibratingRatingWidget,
    'supraglottis': SupraglottisRatingWidget,
    'phase_closure': PhaseClosureWidget,
    'phasesym': PhaseSymmetryWidget,
    'periodicity': RegularityWidget,
    'organic': OrganicSelectionWidget,
    'severity': SeverityWidget,
    'video_quality': VideoQualityWidget,
}

import os

from pathlib import Path

from collections import namedtuple

APPLICATION_NAME = 'VFrate'

Point = namedtuple("Point", "x, y")

DIRECTIONS_X = ['left', 'right']
DIRECTIONS_Y = ['anterior', 'posterior']
DIRECTIONS = DIRECTIONS_X + DIRECTIONS_Y

# Root directory of the project
PROJECT_DIR = Path(os.path.dirname(__file__)).parent
# Resources folder of the project
RESOURCES_DIR = PROJECT_DIR / "resources"

# Default brush size for masking
DEFAULT_BRUSH_SIZE = 50

# Possible glottal closure types and corresponding verbose names
GLOTTAL_CLOSURE_NAMES = {
    'complete': 'Complete',
    'anterior': 'Anterior Gap',
    'posterior': 'Posterior Gap',
    'hourglass': 'Hourglass',
    'spindle': 'Spindle Gap',
    'irregular': 'Irregular',
    'incomplete': 'Incomplete'
}

# Default glottal closure type
DEFAULT_GLOTTAL_CLOSURE = 'complete'
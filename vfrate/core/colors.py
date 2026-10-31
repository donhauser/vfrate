import qdarktheme
from qdarktheme.qtpy.QtGui import QPalette


palette = qdarktheme.load_palette("light")

primary = palette.color(QPalette.ColorRole.Highlight).name()
secondary = "#E8841A"
light = palette.color(QPalette.ColorRole.Light).name()
midlight = palette.color(QPalette.ColorRole.Midlight).name()
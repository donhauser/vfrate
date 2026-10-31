import sys

from PySide6.QtWidgets import QApplication
from vfrate.windows import StartupWindow
import qdarktheme

app = QApplication(sys.argv)
qdarktheme.setup_theme('light')

window = StartupWindow()
window.show()

sys.exit(app.exec())

import sys
from PyQt5.QtCore import Qt, QCoreApplication
from PyQt5.QtWidgets import QApplication

try:
    from mini_yki.arayuz import MiniYKI
except ImportError:
    from arayuz import MiniYKI


if __name__ == "__main__":
    QCoreApplication.setAttribute(Qt.AA_ShareOpenGLContexts)
    app = QApplication(sys.argv)
    pencere = MiniYKI()
    pencere.show()
    sys.exit(app.exec_())

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class Loading_window(QWidget):
    def __init__(self):
        super(Loading_window, self).__init__()

        logo = QPixmap(r":/logo/logo")

        self.setFixedSize(QSize(400, 250))
        self.setWindowFlag(Qt.WindowType.SplashScreen)

        self.layout_ = QVBoxLayout(self)
        self.setLayout(self.layout_)

        self.layout_.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.image = QLabel()
        self.image.setPixmap(logo)
        self.image.setScaledContents(True)
        self.image.setFixedHeight(150)
        self.image.setFixedWidth(150)

        self.text = QLabel("AI 일기장")
        self.text.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layout_.addWidget(self.image)
        self.layout_.addWidget(self.text)

        self.show()

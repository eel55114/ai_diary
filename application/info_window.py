from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QPushButton,
    QSizePolicy,
    QTextBrowser,
    QVBoxLayout,
)

text = """


This application uses the PySide6 of Qt for Python.
Qt is a C++ toolkit for cross-platform application development.
Qt Copyright (C) 2024 The Qt Company Ltd and other contributors.
Qt is licensed under the GNU LGPL version 3, which can be found at https://www.gnu.org/licenses/lgpl-3.0.html

본 소프트웨어는 대한민국 기상청에서 2019년 작성하여 공공누리 제1유형으로 개방한 '기상청_지상(종관, ASOS) 일자료 조회서비스' API를 이용하였으며, 해당 저작물은 기상자료개방포털(https://data.kma.go.kr/cmmn/main.do) 및 공공데이터포털(https://www.data.go.kr)에서 무료로 이용하실 수 있습니다.
"""


class Info_window(QDialog):
    def __init__(self, parent):
        global text
        super(Info_window, self).__init__(parent)
        self.setFixedSize(450, 300)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setWindowFlag(Qt.WindowType.SubWindow)

        layout = QVBoxLayout()
        text_browser = QTextBrowser()
        text_browser.setProperty("textRole", "common")

        text_browser.setText(text)
        layout.addWidget(text_browser)

        btn_close = QPushButton("확인")
        layout.addWidget(btn_close)
        btn_close.clicked.connect(self.close)

        self.setLayout(layout)

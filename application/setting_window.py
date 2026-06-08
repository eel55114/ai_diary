from os.path import isdir

from info_window import Info_window
from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


class SettingsWindow(QMainWindow):
    location_name = [
        "선택안함",
        "서울",
        "인천",
        "대전",
        "세종",
        "광주",
        "대구",
        "울산",
        "부산",
        "강원 / 속초",
        "강원 / 철원",
        "강원 / 대관령",
        "강원 / 북강릉",
        "강원 / 강릉",
        "강원 / 동해",
        "강원 / 원주",
        "강원 / 태백",
        "강원 / 정선",
        "강원 / 영월",
        "강원 / 인제",
        "강원 / 북춘천",
        "강원 / 춘천",
        "강원 / 홍천",
        "강원 / 서산",
        "강원 / 홍성",
        "경기 / 동두천",
        "경기 / 파주",
        "경기 / 백령도",
        "경기 / 수원",
        "경기 / 양평",
        "경기 / 이천",
        "경기 / 강화",
        "경북 / 거창",
        "경북 / 합천",
        "경북 / 밀양",
        "경북 / 울릉도",
        "경북 / 상주",
        "경북 / 포항",
        "경북 / 봉화",
        "경북 / 청송",
        "경북 / 영덕",
        "경북 / 의성",
        "경북 / 구미",
        "경북 / 영천",
        "경북 / 경주",
        "경북 / 울진",
        "경북 / 안 동",
        "경북 / 영주",
        "경북 / 문경",
        "경남 / 통영",
        "경남 / 김해",
        "경남 / 거제",
        "경남 / 남해",
        "경남 / 창원",
        "경남 / 진주",
        "경남 / 북창원",
        "경남 / 의령",
        "경남 / 함양",
        "경남 / 산청",
        "경북 / 양산시",
        "전북 / 부안",
        "전북 / 임실",
        "전북 / 정읍",
        "전북 / 남원",
        "전북 / 장수",
        "전북 / 군산",
        "전북 / 전주",
        "전북 / 고창",
        "전북 / 순창",
        "전남 / 목포",
        "전남 / 완도",
        "전남 / 강진",
        "전남 / 장흥",
        "전남 / 해남",
        "전남 / 진도",
        "전남 / 여수",
        "전남 / 흑산도",
        "전남 / 순천",
        "전남 / 영광",
        "전남 / 보성",
        "전남 / 고흥",
        "전남 / 광양",
        "충북 / 제천",
        "충북 / 보은",
        "충북 / 충주",
        "충북 / 청주",
        "충북 / 추풍령",
        "충남 / 천안",
        "충남 / 보령",
        "충남 / 부여",
        "충남 / 금산",
        "제주 / 제주시",
        "제주 / 고산",
        "제주 / 성산",
        "제주 / 서귀포",
    ]
    location_id = [
        0,
        108,
        112,
        133,
        239,
        156,
        143,
        152,
        159,
        90,
        95,
        100,
        104,
        105,
        106,
        114,
        216,
        217,
        121,
        211,
        93,
        101,
        212,
        129,
        177,
        98,
        99,
        102,
        119,
        202,
        203,
        201,
        284,
        285,
        288,
        115,
        137,
        138,
        271,
        276,
        277,
        278,
        279,
        281,
        283,
        130,
        136,
        272,
        273,
        162,
        253,
        294,
        295,
        155,
        192,
        255,
        263,
        264,
        289,
        257,
        243,
        244,
        245,
        247,
        248,
        140,
        146,
        251,
        254,
        165,
        170,
        259,
        260,
        261,
        268,
        168,
        169,
        174,
        252,
        258,
        262,
        266,
        221,
        226,
        127,
        131,
        135,
        232,
        235,
        236,
        238,
        184,
        185,
        188,
        189,
    ]

    def __init__(self, parent=None):
        super(SettingsWindow, self).__init__(parent)

        self.setWindowTitle("설정")
        self.setFixedSize(600, 500)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setWindowFlag(Qt.WindowType.SubWindow)
        self.info = None

        layout = QVBoxLayout()
        widget = QWidget()
        widget.setLayout(layout)
        self.output = dict()

        grid = QGridLayout()

        self.lb_location = QLabel("지역")
        self.cb_location = QComboBox()
        # self.btn_location = QToolButton()
        self.cb_location.addItems(self.location_name)

        self.lb_directory = QLabel("저장 위치")
        self.text_directory = QLineEdit()
        self.text_directory.setReadOnly(True)
        self.btn_directory = QToolButton()
        self.btn_directory.setFixedSize(QSize(28, 28))

        self.lb_theme = QLabel("테마")
        self.cb_theme = QComboBox()
        self.cb_theme.addItems(["Light", "Dark"])

        self.lb_api_key = QLabel("API Key")
        self.text_api_key = QLineEdit()
        self.btn_api_key = QToolButton()
        self.btn_api_key.setFixedSize(QSize(28, 28))
        self.result_api_key = QLabel()

        self.btn_software_info = QPushButton("프로그램 정보")

        grid.addWidget(
            self.lb_location, 1, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignRight
        )
        grid.addWidget(self.cb_location, 1, 3, 1, 2)
        # grid.addWidget(self.btn_location, 1, 5, 1, 1)

        grid.addWidget(
            self.lb_directory, 2, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignRight
        )
        grid.addWidget(self.text_directory, 2, 3, 1, 4)
        grid.addWidget(self.btn_directory, 2, 7, 1, 1)

        grid.addWidget(self.lb_theme, 3, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.cb_theme, 3, 3, 1, 2)

        grid.addWidget(
            self.lb_api_key, 4, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignRight
        )
        grid.addWidget(self.text_api_key, 4, 3, 1, 4)
        grid.addWidget(self.btn_api_key, 4, 7, 1, 1)
        grid.addWidget(self.result_api_key, 5, 3, 1, 4)

        grid.addWidget(
            self.btn_software_info, 6, 1, 1, 2, alignment=Qt.AlignmentFlag.AlignRight
        )
        grid.addWidget(QWidget(), 7, 0, 1, 7)

        for i in range(1, 9):
            grid.setColumnStretch(i, 8)

        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(2, 1)

        for i in range(0, 8):
            grid.setRowStretch(i, 5)
        grid.setRowStretch(5, 1)

        button_layout = QHBoxLayout()
        self.btn_save = QPushButton("저장")
        self.btn_close = QPushButton("취소")

        button_layout.addStretch(10)
        button_layout.addWidget(self.btn_save)
        button_layout.addWidget(self.btn_close)

        layout.addLayout(grid)
        layout.addLayout(button_layout)

        self.btn_close.clicked.connect(self.close)
        self.btn_software_info.clicked.connect(self.show_info)
        self.btn_directory.clicked.connect(self.change_path)

        self.text_api_key.textChanged.connect(
            lambda: self.settingChanged("api_key", self.text_api_key.text())
        )
        self.text_directory.textChanged.connect(
            lambda: self.settingChanged("root_directory", self.text_directory.text())
        )
        self.cb_location.currentIndexChanged.connect(
            lambda: self.settingChanged("location", self.cb_location.currentIndex())
        )
        self.cb_theme.currentIndexChanged.connect(
            lambda: self.settingChanged("is_dark", self.cb_theme.currentIndex())
        )
        self.text_api_key.textChanged.connect(
            lambda: self.settingChanged("api_key", self.text_api_key.text())
        )

        self.setCentralWidget(widget)

    def init_icons(self, icons):
        self.btn_directory.setIcon(icons.SFOLDER)
        self.btn_directory.setIconSize(QSize(20, 20))
        self.btn_api_key.setIcon(icons.PLAYER_OUTLINK)
        self.btn_api_key.setIconSize(QSize(20, 20))

    def change_path(self):
        dialog = QFileDialog()
        dialog.setFileMode(QFileDialog.FileMode.Directory)
        dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)

        if dialog.exec() == QFileDialog.DialogCode.Accepted:
            selected_directory = dialog.selectedFiles()[0]
            self.text_directory.setText(selected_directory)

    def settingChanged(self, field, value):
        if field == "location":
            self.output[field] = self.location_id[value]
        else:
            self.output[field] = value

        self.btn_save.setDisabled(False)

    def show(self):
        super().show()
        self.btn_save.setDisabled(True)

    def save_settings(self):
        if isdir(self.output["root_directory"]):
            result = self.output
            self.close()
            return result
        else:
            message = QMessageBox()
            message.setWindowTitle("저장 위치 경고")
            message.setText(
                f"다음 저장 위치는 유효한 폴더가 아닙니다. {self.output['root_directory']}"
            )
            btn_yes = QPushButton("예")
            message.addButton(btn_yes, QMessageBox.ButtonRole.YesRole)
            message.exec()
            return

    def show_info(self):
        if not self.info:
            self.info = Info_window(self)
            self.info.exec()
        else:
            self.info.exec()

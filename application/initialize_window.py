import sys
from os.path import join as pathjoin
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QStackedLayout,
    QVBoxLayout,
    QWidget,
)


class InitWindow(QMainWindow):
    def __init__(self, theme):
        super().__init__()
        self.setWindowTitle("AI일기장")
        self.setFixedSize(700, 400)
        self.setWindowIcon(theme.LIGHT.LOGO)

        self.stacked_layout = QStackedLayout()
        self.is_valid_close = 0
        self.loop = None

        self.settings = {
            "is_dark": 0,
            "location": 0,
            "root_directory": "",
            "initialized": 1,
            "api_key": None,
        }

        self.stacked_layout.addWidget(self.create_page1())
        self.stacked_layout.addWidget(self.create_page2())
        self.stacked_layout.addWidget(self.create_page3())
        self.stacked_layout.addWidget(self.create_page4())
        self.stacked_layout.addWidget(self.create_page5())

        self.btn_prev = QPushButton("이전")
        self.btn_next = QPushButton("다음")
        self.btn_prev.setFixedWidth(110)
        self.btn_next.setFixedWidth(110)
        self.btn_prev.setVisible(False)

        self.btn_prev.clicked.connect(self.show_previous_page)
        self.btn_next.clicked.connect(self.show_next_page)
        self.stacked_layout.currentChanged.connect(self.set_button)

        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(20, 20, 20, 20)
        button_layout.addStretch()
        button_layout.addWidget(self.btn_prev)
        button_layout.addWidget(self.btn_next)

        main_layout = QVBoxLayout()
        main_layout.addLayout(self.stacked_layout)
        main_layout.addLayout(button_layout)

        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        self.show()

    def closeEvent(self, event):
        if self.is_valid_close:
            if hasattr(self, "loop"):
                self.loop.quit()
        else:
            sys.exit()

    def create_page1(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        title = QLabel("환영합니다")
        title.setProperty("textRole", "title")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignLeft)
        return page

    def create_page2(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        title = QLabel("오늘을 기록하세요")
        title.setProperty("textRole", "title")
        text = QLabel(
            "AI 일기장은 일기를 분석하고 오늘의 분위기에 가장 잘 어울리는 음악을 추천합니다."
        )
        text.setProperty("textRole", "large")
        layout.addWidget(title)
        layout.addWidget(text)
        layout.addStretch()
        return page

    def create_page3(self):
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
        # location_name = ['선택안함', '서울','인천','대전','세종','광주','대구','울산','부산','강원 / 속초','강원 / 철원',
        #              '강원 / 대관령','강원 / 북강릉','강원 / 강릉','강원 / 동해','강원 / 원주','강원 / 태백',
        #              '강원 / 정선','강원 / 영월','강원 / 인제','강원 / 북춘천','강원 / 춘천','강원 / 홍천',
        #              '강원 / 서산','강원 / 홍성','경기 / 동두천','경기 / 파주','경기 / 백령도','경기 / 수원',
        #              '경기 / 양평','경기 / 이천','경기 / 강화','경북 / 거창','경북 / 합천','경북 / 밀양',
        #              '경북 / 울릉도','경북 / 상주','경북 / 포항','경북 / 봉화','경북 / 청송','경북 / 영덕',
        #              '경북 / 의성','경북 / 구미','경북 / 영천','경북 / 경주','경북 / 울진','경북 / 안 동',
        #              '경북 / 영주','경북 / 문경','경남 / 통영','경남 / 김해','경남 / 거제','경남 / 남해',
        #              '경남 / 창원','경남 / 진주','경남 / 북창원','경남 / 의령','경남 / 함양','경남 / 산청',
        #              '경북 / 양산시','전북 / 부안','전북 / 임실','전북 / 정읍','전북 / 남원','전북 / 장수',
        #              '전북 / 군산','전북 / 전주','전북 / 고창','전북 / 순창','전남 / 목포','전남 / 완도',
        #              '전남 / 강진','전남 / 장흥','전남 / 해남','전남 / 진도','전남 / 여수','전남 / 흑산도',
        #              '전남 / 순천','전남 / 영광','전남 / 보성','전남 / 고흥','전남 / 광양','충북 / 제천',
        #              '충북 / 보은','충북 / 충주','충북 / 청주','충북 / 추풍령','충남 / 천안','충남 / 보령',
        #              '충남 / 부여','충남 / 금산','제주 / 제주시','제주 / 고산','제주 / 성산','제주 / 서귀포']
        # location_id = [0,108,112,133,239,156,143,152,159,90,95,100,104,105,106,114,216,217,121,211,93,101,212,
        #            129,177,98,99,102,119,202,203,201,284,285,288,115,137,138,271,276,277,278,279,281,
        #            283,130,136,272,273,162,253,294,295,155,192,255,263,264,289,257,243,244,245,247,248,
        #            140,146,251,254,165,170,259,260,261,268,168,169,174,252,258,262,266,221,226,127,131,
        #            135,232,235,236,238,184,185,188,189]

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        title = QLabel("사용자 옵션")
        title.setProperty("textRole", "title")
        text = QLabel("지역을 선택하시면 날씨 정보를 자동으로 입력할 수 있어요.")
        text.setProperty("textRole", "large")

        location = QHBoxLayout()
        lb_location = QLabel("지역")
        lb_location.setProperty("textRole", "common")
        cb_location = QComboBox()
        cb_location.addItems(location_name)
        cb_location.setFixedWidth(200)

        location.addWidget(lb_location)
        location.addWidget(cb_location)
        location.addStretch()
        theme = QHBoxLayout()
        lb_theme = QLabel("테마")
        lb_theme.setProperty("textRole", "common")
        self.cb_theme = QComboBox()
        self.cb_theme.addItems(["Light", "Dark"])
        cb_location.setFixedWidth(150)

        theme.addWidget(lb_theme)
        theme.addWidget(self.cb_theme)
        theme.addStretch()

        cb_location.currentIndexChanged.connect(
            lambda x: self.change_settings("location", location_id[x])
        )
        self.cb_theme.currentIndexChanged.connect(
            lambda x: self.change_settings("is_dark", x)
        )

        layout.addWidget(title)
        layout.addWidget(text)
        layout.addLayout(location)
        layout.addLayout(theme)
        layout.addStretch()
        return page

    def change_path(self):
        dialog = QFileDialog()
        dialog.setFileMode(QFileDialog.FileMode.Directory)
        dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)

        if dialog.exec() == QFileDialog.DialogCode.Accepted:
            self.edit_dir.setText(dialog.selectedFiles()[0])
            self.change_settings("root_directory", dialog.selectedFiles()[0])

    def create_page4(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        title = QLabel("일기 저장 위치 선택")
        title.setProperty("textRole", "title")
        dir = QHBoxLayout()
        lb_dir = QLabel("저장 위치")
        self.edit_dir = QLineEdit()
        self.edit_dir.setFixedWidth(350)
        self.edit_dir.setReadOnly(True)

        self.change_settings(
            "root_directory", pathjoin(Path.home(), "Documents", "AIDiary")
        )
        self.edit_dir.setText(self.settings["root_directory"])

        btn_dir = QPushButton("폴더 찾기")

        dir.addWidget(lb_dir)
        dir.addWidget(self.edit_dir)
        dir.addWidget(btn_dir)
        dir.addStretch()

        btn_dir.clicked.connect(self.change_path)

        layout.addWidget(title)
        layout.addLayout(dir)
        layout.addStretch()
        return page

    def create_page5(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        title = QLabel("개인용 API Key 입력")
        title.setProperty("textRole", "title")
        text_1 = QLabel("""설정이 거의 끝났습니다!""")
        text_2 = QLabel("""개인용 OpenAI API Key를 사용하시면 자유롭게 일기를 분석하실 수 있습니다.
Key를 등록하는 것은 필수가 아닙니다!
그러나 등록하지 않은 사용자는 하루 3회, 회당 최대 1500자의 일기만 분석하실 수 있습니다.
개인용 API Key는 platform.openai.com에서 발급받으실 수 있습니다.
키를 등록하기 전 OpenAI의 이용료 정책을 반드시 확인하세요.""")
        text_1.setProperty("textRole", "large")
        text_2.setProperty("textRole", "common")
        key = QHBoxLayout()
        lb_key = QLabel("API Key")
        edit_key = QLineEdit()
        edit_key.setFixedWidth(400)
        btn_key_confirm = QPushButton("등록")
        btn_key_delete = QPushButton("키 삭제")

        key.addWidget(lb_key)
        key.addWidget(edit_key)
        key.addWidget(btn_key_confirm)
        key.addWidget(btn_key_delete)
        key.addStretch()

        btn_key_confirm.clicked.connect(
            lambda: self.change_settings("api_key", edit_key.text())
        )
        btn_key_delete.clicked.connect(lambda: edit_key.setText(""))
        btn_key_delete.clicked.connect(lambda: self.change_settings("api_key", ""))
        layout.addWidget(title)
        layout.addWidget(text_1)
        layout.addWidget(text_2)
        layout.addLayout(key)
        layout.addStretch()
        return page

    def change_settings(self, field, value):
        self.settings[field] = value

    def set_button(self):
        index = self.stacked_layout.currentIndex()
        if index == 0:
            self.btn_prev.setVisible(False)
        else:
            self.btn_prev.setVisible(True)
        if index == self.stacked_layout.count() - 1:
            self.btn_next.setText("마치기")
            self.btn_next.setProperty("is_important", "yes")
            self.btn_next.style().polish(self.btn_next)
            self.btn_next.update()
        else:
            self.btn_next.setText("다음")
            self.btn_next.setProperty("is_important", "no")
            self.btn_next.style().polish(self.btn_next)
            self.btn_next.update()

    def show_previous_page(self):
        current_index = self.stacked_layout.currentIndex()
        if current_index > 0:
            self.stacked_layout.setCurrentIndex(current_index - 1)

    def show_next_page(self):
        current_index = self.stacked_layout.currentIndex()
        if current_index < self.stacked_layout.count() - 1:
            self.stacked_layout.setCurrentIndex(current_index + 1)
        elif current_index == self.stacked_layout.count() - 1:
            self.close()

    def close(self):
        self.is_valid_close = 1
        return super().close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = InitWindow()
    sys.exit(app.exec())

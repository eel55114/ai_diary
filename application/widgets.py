from datetime import datetime
from os import path

from PySide6.QtCore import QDate, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QAction, QDesktopServices, QResizeEvent
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QCheckBox,
    QDateEdit,
    QFileSystemModel,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QSizePolicy,
    QSlider,
    QSplitter,
    QStackedLayout,
    QStatusBar,
    QTextBrowser,
    QTextEdit,
    QToolButton,
    QTreeView,
    QVBoxLayout,
    QWidget,
)
from tools import Font, NumberSortModel, unix_time_formatter


class MenuButton(QToolButton):
    def __init__(self):
        super(MenuButton, self).__init__()

        self.setIconSize(QSize(28, 28))
        self.setFixedSize(35, 35)
        self.setToolTipDuration(1)


class MenuBar(QWidget):
    def __init__(self):
        super(MenuBar, self).__init__()

        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        self.setBaseSize(50, 100)

        self.layout_ = QVBoxLayout()

        self.btn_fold = MenuButton()
        self.btn_fold.setCheckable(True)
        self.btn_fold.setToolTip("파일 탐색기 접기")

        self.btn_search = MenuButton()
        self.btn_write_new = MenuButton()
        self.btn_write_new.setToolTip("새 파일")

        self.btn_settings = MenuButton()
        self.btn_settings.setToolTip("설정")

        self.layout_.addWidget(self.btn_fold)
        self.layout_.addStretch(1)
        # self.layout.addWidget(self.btn_search)
        self.layout_.addWidget(self.btn_write_new)
        self.layout_.addStretch(10)

        self.layout_.addWidget(self.btn_settings)
        self.layout_.setContentsMargins(0, 0, 0, 0)

        self.setLayout(self.layout_)

    def init_icons(self, Icons):
        self.btn_fold.setIcon(Icons.FOLD_EXPLORER)
        self.btn_search.setIcon(Icons.SEARCH)
        self.btn_write_new.setIcon(Icons.CREATE_FILE)
        self.btn_settings.setIcon(Icons.SETTINGS)


class EditToolBarTitle(QLineEdit):
    def __init__(self):
        super(EditToolBarTitle, self).__init__()

        self.setMinimumHeight(30)
        self.setFont(Font(13))
        self.setContentsMargins(10, 10, 10, 0)


class EditToolBar(QGridLayout):
    def __init__(self):
        super(EditToolBar, self).__init__()

        self.edt_title = QLineEdit()
        self.edt_title.setMinimumHeight(30)
        self.edt_title.setFont(Font(13))
        self.setContentsMargins(10, 10, 10, 0)

        lb_date = QLabel("날짜")
        self.edt_date = QDateEdit()
        self.edt_date.setDisplayFormat("yyyy - MM - dd")
        self.chk_date = QCheckBox("오늘 날짜로")
        self.edt_date.setDate(self.get_QDate())
        self.edt_date.setMinimumWidth(175)
        self.chk_date.toggled.connect(self.set_today)
        self.chk_date.toggle()

        self.auto_weather = ""
        lb_weather = QLabel("날씨")
        self.edt_weather = QLineEdit()
        self.chk_weather = QCheckBox("자동 입력")
        self.chk_weather.toggled.connect(self.set_now_weather)

        self.btn_close = QPushButton("닫기")
        self.btn_confirm = QPushButton("일기 마치기")
        self.btn_confirm.setProperty("is_important", "yes")
        self.btn_save = QPushButton("저장")

        self.addWidget(self.edt_title, 0, 0, 1, 7)

        self.addWidget(self.btn_close, 0, 8, 1, 1)
        self.addWidget(self.btn_confirm, 0, 9, 1, 1)
        self.addWidget(self.btn_save, 0, 10, 1, 1)

        self.addWidget(lb_date, 1, 0, 1, 1)
        self.addWidget(self.edt_date, 1, 1, 1, 4)
        self.addWidget(self.chk_date, 1, 5, 1, 1)

        self.addWidget(lb_weather, 1, 7, 1, 1)
        self.addWidget(self.edt_weather, 1, 8, 1, 2)
        self.addWidget(self.chk_weather, 1, 10, 1, 1)

        for i in range(11):
            self.setColumnStretch(i, 2)

        self.setRowStretch(0, 10)
        self.setRowStretch(1, 1)

    def reset(self, extension=None):
        if extension == ".aid":
            self.btn_save.setText("저장")
            self.btn_confirm = QPushButton("일기 마치기")
        elif extension == ".aic":
            self.btn_save.setText("수정")
            self.btn_confirm = QPushButton("다시 분석하기")
        self.init_title()
        self.edt_weather.setText("")

    def init_title(self):
        today = datetime.today()
        self.edt_title.setText(f"{today.year}년 {today.month}월 {today.day}일")

    def get_QDate(self, date=None):
        if date == None:
            date = datetime.today()
        elif type(date) == str:
            date = datetime.strptime(date, "%Y-%m-%d")
        return QDate(date.year, date.month, date.day)

    def set_today(self, event):
        if event:
            self.temp_date = self.edt_date.date()
            self.edt_date.setDate(self.get_QDate())
            self.edt_date.setEnabled(False)
        else:
            self.edt_date.setDate(self.temp_date)
            self.edt_date.setEnabled(True)

    def set_now_weather(self):
        if self.chk_weather.isChecked():
            self.user_weather = self.edt_weather.text()
            self.edt_weather.setText(self.auto_weather)
            self.edt_weather.setEnabled(False)
        else:
            self.edt_weather.setText(self.user_weather)
            self.edt_weather.setEnabled(True)


class InfoBar(QStatusBar):
    def __init__(self) -> None:
        super(InfoBar, self).__init__()

        self.info_icon = QLabel()
        self.text_info = QLabel("0자")
        self.text_info.setToolTip(
            "개인용 API key가 없는 사용자는 1500자 이상의 일기를 분석할 수 없습니다"
        )
        self.line_info = QLabel("0줄")
        self.file_info = QLabel("")
        self.text_info.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.line_info.setAlignment(Qt.AlignmentFlag.AlignRight)

        self.text_info.setMinimumWidth(70)
        self.line_info.setMinimumWidth(70)

        self.addWidget(self.file_info)
        self.addPermanentWidget(self.info_icon)
        self.addPermanentWidget(self.text_info)
        self.addPermanentWidget(self.line_info)
        self.setSizeGripEnabled(False)
        self.setFixedHeight(25)


class AbstractLayerWidget(QWidget):
    def __init__(self):
        super(AbstractLayerWidget, self).__init__()

        self.layout = QVBoxLayout(self)

        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.setContentsMargins(0, 0, 0, 0)


class EmptyLayerWidget(AbstractLayerWidget):
    def __init__(self):
        super(EmptyLayerWidget, self).__init__()

        self.btn_new_file = QPushButton("새 일기")
        self.btn_random = QPushButton("무작위 파일")
        self.btn_search = QPushButton("검색")

        # self.btn_new_file.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        # self.btn_search.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        # self.layout.addWidget(self.btn_new_file)
        # self.layout.addWidget(self.btn_random)
        # self.layout.addWidget(self.btn_search)


class ViewerLayerWidget(AbstractLayerWidget):
    def __init__(self):
        super(ViewerLayerWidget, self).__init__()

        self.viewer = QTextBrowser()
        self.toolbar = ViewToolbar()
        self.layout().addLayout(self.toolbar)
        self.layout().addWidget(self.viewer)

        self.layout().setStretchFactor(self.toolbar, 0)
        self.layout().setStretchFactor(self.viewer, 1)

    def init_icons(self, icons):
        self.toolbar.init_icons(icons)


class EditorLayerWidget(AbstractLayerWidget):
    def __init__(self):
        super(EditorLayerWidget, self).__init__()

        self.editor = QTextEdit()
        self.editor.setAcceptRichText(False)
        self.toolbar = EditToolBar()

        self.layout().addLayout(self.toolbar)
        self.layout().addWidget(self.editor)

    def reset(self, extension=None):
        self.toolbar.reset(extension)
        self.editor.setText("")


class MainStackWidget(QWidget):
    LAYER_EMPTY = 0
    LAYER_VIEWER = 1
    LAYER_EDITOR = 2

    def __init__(self):
        super(MainStackWidget, self).__init__()

        self.layout_ = QVBoxLayout(self)
        self.stack_layout = QStackedLayout()

        self.layout_.setSpacing(0)
        self.layout_.setContentsMargins(5, 0, 0, 0)
        self.stack_layout.setContentsMargins(0, 0, 0, 0)

        self.infobar = InfoBar()

        self.layout_.addLayout(self.stack_layout)
        self.layout_.addWidget(self.infobar)

        self.empty = EmptyLayerWidget()
        self.editor = EditorLayerWidget()
        self.viewer = ViewerLayerWidget()

        self.stack_layout.addWidget(self.empty)
        self.stack_layout.addWidget(self.viewer)
        self.stack_layout.addWidget(self.editor)

        self.setLayout(self.layout_)

    def init_icons(self, icons):
        self.viewer.init_icons(icons)

    def goto_editor(self):
        self.set_layer(self.LAYER_EDITOR)

    def set_layer(self, layer_index: int) -> None:
        self.stack_layout.setCurrentIndex(layer_index)
        self.viewer.toolbar.player.player_reset()


class MainSplitter(QSplitter):
    def __init__(self):
        super(MainSplitter, self).__init__()

        self.setOrientation(Qt.Orientation.Horizontal)

        self.file_tree = FileTree()
        self.file_tree.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.addWidget(self.file_tree)

        self.stack = MainStackWidget()
        self.stack.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.addWidget(self.stack)

        self.setSizes([300, 600])

        self.handle_position = self.sizes()[0]
        self.setStretchFactor(0, 0)
        self.setStretchFactor(1, 100)


class CustomFileSystemModel(QFileSystemModel):
    def __init__(self):
        super(CustomFileSystemModel, self).__init__()

        # self.setIconProvider(CustomIcon())

    def __file_type(self, path):
        extension = path[path.rfind(".") + 1 :].lower()
        if extension in ["aid", "aic"]:
            return "diary file"
        elif extension in ["jpg", "png", "jpeg", "gif", "webp", "bmp"]:
            return "image file"
        else:
            return "others"

    def data(self, index, role):
        try:
            if role == Qt.ItemDataRole.DisplayRole and not self.isDir(index):
                mtime = path.getmtime(self.filePath(index))
                if index.column() == 1:
                    return unix_time_formatter(mtime)
                elif index.column() == 2:
                    return mtime
                elif index.column() == 3:
                    return self.__file_type(self.filePath(index))
            return super().data(index, role)
        except FileNotFoundError:
            return None

    def headerData(self, section, orientation, role):
        if section == 1 and role == Qt.ItemDataRole.DisplayRole:
            return "Date"
        elif section == 2 and role == Qt.ItemDataRole.DisplayRole:
            return "Timestamp"
        elif section == 3 and role == Qt.ItemDataRole.DisplayRole:
            return "File type"
        return super().headerData(section, orientation, role)


class FileTree(QTreeView):
    modelChanged = Signal(bool)

    def __init__(self):
        super(FileTree, self).__init__()

        self.model_ = CustomFileSystemModel()
        self.setModel(self.model_)
        self.sorting_model = NumberSortModel()

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setHeaderHidden(True)

        self.setBaseSize(350, 100)
        self.setColumnWidth(0, 260)
        self.setColumnWidth(1, 80)

        self.setMinimumWidth(250)
        self.setMaximumWidth(450)

        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

    def index_from_proxy(self, index):
        return self.sorting_model.mapToSource(index)

    def file_path(self, index):
        proxy_index = self.index_from_proxy(index)
        return self.model_.filePath(proxy_index)

    def init_model(self, path):
        if path == None:
            self.modelChanged.emit(False)
            self.model_ = CustomFileSystemModel()
            return

        self.modelChanged.emit(True)
        self.path = path
        self.model_.setRootPath(self.path)

        self.sorting_model.setSourceModel(self.model_)

        self.setModel(self.sorting_model)

        self.setRootIndex(
            self.sorting_model.mapFromSource(self.model_.index(self.path))
        )

        # self.setSortingEnabled(True)
        self.sortByColumn(2, Qt.SortOrder.DescendingOrder)

        self.hideColumn(2)
        self.hideColumn(3)

    def resizeEvent(self, event: QResizeEvent) -> None:
        width = self.size().width()
        self.setColumnWidth(0, width - 100)
        self.setColumnWidth(1, 80)


class ViewToolbar(QHBoxLayout):
    def __init__(self):
        super(ViewToolbar, self).__init__()

        info_layout = QVBoxLayout()
        info_layout.setSpacing(0)
        self.menu = ViewMenu()

        self.setContentsMargins(10, 10, 10, 0)
        self.title = QLabel("---")
        self.title.setMinimumSize(350, 0)
        self.title.setFont(Font(16))

        top_layout = QHBoxLayout()
        top_layout.setContentsMargins(0, 0, 0, 0)

        self.date = QLabel("------")
        self.date.setMinimumSize(100, 0)
        self.date.setFont(Font(10))

        self.weather = QLabel("--")
        self.weather.setFont(Font(10))
        top_layout.addWidget(self.date)
        top_layout.addStretch()
        top_layout.addWidget(self.weather)
        top_layout.addStretch(3)

        self.player = MusicPlayer()
        self.player.setDisabled(True)

        info_layout.addLayout(top_layout)
        info_layout.addWidget(self.title)
        info_layout.addWidget(self.player)

        button_layout = QVBoxLayout()
        self.btn_menu = MenuButton()
        self.btn_menu.setFixedSize(QSize(30, 30))
        self.btn_menu.setIconSize(QSize(25, 25))

        button_layout.addWidget(self.btn_menu)
        button_layout.addStretch()

        self.addLayout(info_layout)
        self.addLayout(button_layout)

    def display_menu(self):
        self.menu.exec()

    def init_icons(self, icons):
        self.player.init_icons(icons)
        self.btn_menu.setIcon(icons.MENU)

    def set_music(self, music_title="", music_artist="", music_id=""):
        if music_title == "":
            self.player.set_music_info("추천된 음악이 없습니다", "---")
            self.player.set_player("")
        else:
            self.player.set_music_info(music_title, music_artist)
            self.player.set_player(music_id)
        self.player.setEnabled(self.player.is_available)


class ViewMenu(QMenu):
    def __init__(self):
        super(ViewMenu, self).__init__()

        self.edit = QAction("수정", self)
        self.analize = QAction("다시 분석하기", self)
        self.change_music = QAction("음악 다시 찾기", self)
        self.delete = QAction("삭제", self)
        self.delete.setProperty("is_warn", "yes")

        self.addAction(self.edit)
        self.addAction(self.analize)
        self.addAction(self.change_music)
        self.addAction(self.delete)

    def set_by_file(self, file):
        if file.extension == ".aic":
            self.set_aic()
        else:
            self.set_aid()

        if file.metadata.tag["keywords"]:
            self.change_music.setDisabled(False)
        else:
            self.change_music.setDisabled(True)

    def set_aid(self):
        self.edit.setText("이어서 작성")
        self.analize.setText("일기 마치기")
        self.change_music.setDisabled(True)

    def set_aic(self):
        self.edit.setText("수정")
        self.analize.setText("다시 분석하기")
        self.change_music.setDisabled(False)


class MusicPlayer(QWidget):
    def __init__(self):
        super(MusicPlayer, self).__init__()

        layout = QHBoxLayout()
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self.player = QWebEngineView()
        self.player.page().settings().setAttribute(
            QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False
        )
        self.player.setDisabled(True)

        self.player.setFixedSize(QSize(80, 80))

        title_layout = QVBoxLayout()
        self.music_title = QLabel("추천된 음악이 없습니다")
        self.music_title.setFont(Font(12))
        self.music_artist = QLabel("---")
        self.music_artist.setFont(Font(9))

        music_control_layout = QHBoxLayout()
        self.btn_play = QToolButton()
        self.btn_reset = QToolButton()
        self.btn_play.setDisabled(True)
        self.btn_reset.setDisabled(True)
        self.is_playing = False
        self.is_available = False

        self.music_slider = QSlider()
        self.music_slider.setOrientation(Qt.Orientation.Horizontal)
        self.btn_link = QToolButton()
        self.btn_link.setDisabled(True)
        music_control_layout.addWidget(self.btn_play)
        music_control_layout.addWidget(self.btn_reset)
        music_control_layout.addWidget(self.music_slider)
        music_control_layout.addWidget(self.btn_link)

        title_layout.addWidget(self.music_title)

        title_layout.addWidget(self.music_artist)
        title_layout.addStretch()
        title_layout.addLayout(music_control_layout)

        self.btn_play.clicked.connect(self.music_play)
        self.btn_reset.clicked.connect(self.music_reset)
        self.btn_link.clicked.connect(self.open_url)
        # self.btn_reset.clicked.connect(self.pause)
        self.player.loadFinished.connect(self.button_unlock)

        self.play_timer = QTimer()
        self.play_timer.timeout.connect(self.__sync_play_info)

        self.is_slider_clicked = False
        self.music_slider.sliderPressed.connect(self.__slider_pressed)
        self.music_slider.sliderReleased.connect(self.__slider_released)
        # self.music_slider.sliderMoved()

        layout.addWidget(self.player)
        layout.addLayout(title_layout)
        self.setLayout(layout)

    def init_icons(self, Icons):
        self.btn_play.setIcon(Icons.PLAYER_PLAY)
        self.btn_reset.setIcon(Icons.PLAYER_STOP)
        self.btn_link.setIcon(Icons.PLAYER_OUTLINK)

    def open_url(self):
        if self.is_available:
            QDesktopServices.openUrl(f"https://www.youtube.com/watch?v={self.music_id}")

    def player_reset(self):
        self.play_timer.stop()
        self.set_player("")
        self.is_playing = False
        self.music_slider.setValue(0)

    def init_play_info(self):
        if self.is_available:
            self.player.page().runJavaScript(
                "player.getDuration();", 0, self.set_slider
            )

    def set_slider(self, e):
        try:
            self.music_slider.setMaximum(e)
        except Exception:
            pass

    def __slider_pressed(self):
        self.is_slider_clicked = True

    def __slider_released(self):
        self.is_slider_clicked = False
        self.player.page().runJavaScript(
            f"player.seekTo({self.music_slider.value()});", 0
        )
        if self.music_slider.value() >= self.music_slider.maximum() - 1:
            self.player.page().runJavaScript("player.pauseVideo();", 0)
            self.play_timer.stop()
            self.is_playing = False

    def __slider_setValue(self, value):
        self.music_slider.setValue(value)
        if value >= self.music_slider.maximum() - 1:
            self.play_timer.stop()

    def __sync_play_info(self):
        if self.is_available and not self.is_slider_clicked:
            self.player.page().runJavaScript(
                "player.getCurrentTime();", 0, self.__slider_setValue
            )

    def button_unlock(self):
        self.btn_play.setDisabled(False)
        self.btn_reset.setDisabled(False)
        self.btn_link.setDisabled(False)
        if self.is_available:
            self.music_play()
            self.music_play()

        "일단 임시로 붙여놓음"
        self.init_play_info()

    def set_music_info(self, music_title, music_artist):
        self.music_title.setText(music_title)
        self.music_artist.setText(music_artist)

    def music_reset(self):
        self.is_playing = False
        self.player.page().runJavaScript("player.pauseVideo();", 0)

        self.player.page().runJavaScript("player.seekTo(0);", 0)
        self.play_timer.stop()
        self.music_slider.setValue(0)

    def music_play(self):
        if self.is_playing:
            self.player.page().runJavaScript("player.pauseVideo();", 0)
            self.play_timer.stop()
        else:
            self.player.page().runJavaScript("player.playVideo();", 0)
            self.play_timer.start(800)
        self.is_playing = not self.is_playing

    def set_player(self, music_id):
        if music_id == "":
            self.music_id = music_id
            self.player.setHtml("")
            self.is_available = False
        else:
            self.music_id = music_id
            self.is_available = True
            self.player.setHtml(f"""<!DOCTYPE html><html><head><style>
body {{transform: scale(0.5);transform-origin: top left;position: relative;width: 200%;height: 200%;}}
#player {{position: absolute;top: 0;left: 0;}}</style>
</head><body style="padding: 0; margin: 0; overflow: hidden;"><div id="player"></div>
<script>
const tag = document.createElement('script');

tag.src = "https://www.youtube.com/iframe_api";
const script = document.getElementsByTagName('script')[0];
script.parentNode.insertBefore(tag, script);

let player;
function onYouTubeIframeAPIReady() {{
player = new YT.Player('player', {{
height: '160',
width: '160',
videoId: '{music_id}',
playerVars: {{
'playsinline': 1,
'controls': 0,
'diasblekb': 1,
}},
}});
}}

</script></body></html>""")

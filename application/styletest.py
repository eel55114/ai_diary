import os
from datetime import datetime

from PySide6.QtCore import QDate, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QCursor, QResizeEvent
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
    QMainWindow,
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


class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()

        self.setWindowTitle("일기")
        self.resize(1000, 600)

        self.SPLIT = MainSplitter()
        self.FILE_TREE = self.SPLIT.file_tree
        self.STACK = self.SPLIT.stack
        self.EDITOR = self.STACK.editor
        self.VIEWER = self.STACK.viewer
        self.EDITOR_TOOLBAR = self.EDITOR.toolbar
        self.VIEWER_TOOLBAR = self.VIEWER.toolbar
        self.FILE = DiaryFileManager()

        self.root_dir = None

        self.FILE_TREE.init_model(self.root_dir)
        self.setting_window = None

        layout = QHBoxLayout()

        self.temp_menu = TempMenuBar()
        layout.addWidget(self.temp_menu)
        layout.addWidget(self.SPLIT)

        widget = QWidget()
        widget.setLayout(layout)
        widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.setCentralWidget(widget)

    def init_icons(self, Icons):
        self.temp_menu.init_icons(Icons)
        self.VIEWER_TOOLBAR.player.init_icons(Icons)

    def fold_file_tree(self):
        if self.temp_menu.btn_fold.isChecked():
            self.split_size = self.SPLIT.sizes()[0]
            self.SPLIT.setSizes([0, 1])
        else:
            self.SPLIT.setSizes([self.split_size, 1])

    def item_selected(self, index):
        if not self.FILE_TREE.model.isDir(self.FILE_TREE.index_from_proxy(index)):
            self.read_file(self.FILE_TREE.file_path(index))

    def set_current_file(self, path):
        self.FILE.set_current_file(path)


class MenuButton(QToolButton):
    def __init__(self):
        super(MenuButton, self).__init__()

        self.setIconSize(QSize(25, 25))
        self.setFixedSize(32, 32)


class TempMenuBar(QWidget):
    def __init__(self):
        super(TempMenuBar, self).__init__()

        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        self.setBaseSize(50, 100)

        self.layout_ = QVBoxLayout()

        self.btn_fold = MenuButton()
        self.btn_fold.setCheckable(True)

        self.btn_search = MenuButton()
        self.btn_write_new = MenuButton()

        self.btn_change_dir = MenuButton()
        self.btn_settings = MenuButton()

        self.layout_.addWidget(self.btn_fold)
        self.layout_.addStretch(1)
        self.layout_.addWidget(self.btn_search)
        self.layout_.addWidget(self.btn_write_new)
        self.layout_.addStretch(10)

        self.layout_.addWidget(self.btn_change_dir)
        self.layout_.addWidget(self.btn_settings)
        self.layout_.setContentsMargins(0, 0, 0, 0)

        self.setLayout(self.layout_)

    def init_icons(self, Icons):
        self.btn_fold.setIcon(Icons.FOLD_EXPLORER)
        self.btn_search.setIcon(Icons.SEARCH)
        self.btn_write_new.setIcon(Icons.CREATE_FILE)
        self.btn_change_dir.setIcon(Icons.FOLDER)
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

        # self.btn_bold = QToolButton()
        # self.btn_italic = QToolButton()
        # self.btn_underline = QToolButton()
        # self.btn_font = QToolButton()

        lb_date = QLabel("날짜")
        self.edt_date = QDateEdit()
        self.edt_date.setDisplayFormat("yyyy  -  MM  -  dd")
        self.chk_date = QCheckBox("오늘 날짜로")
        self.edt_date.setDate(self.get_QDate())
        self.edt_date.setMinimumWidth(165)
        self.chk_date.toggle()

        lb_weather = QLabel("날씨")
        self.edt_weather = QLineEdit()
        self.chk_weather = QCheckBox("오늘 날씨로")

        self.btn_save = QPushButton("중간 저장")
        self.btn_confirm = QPushButton("일기 마치기")

        self.addWidget(self.edt_title, 0, 0, 1, 8)

        self.addWidget(self.btn_save, 0, 9, 1, 1)
        self.addWidget(self.btn_confirm, 0, 10, 1, 1)

        self.addWidget(lb_date, 1, 0, 1, 1)
        self.addWidget(self.edt_date, 1, 1, 1, 4)
        self.addWidget(self.chk_date, 1, 5, 1, 1)

        self.addWidget(lb_weather, 1, 7, 1, 1)
        self.addWidget(self.edt_weather, 1, 8, 1, 2)
        self.addWidget(self.chk_weather, 1, 10, 1, 1)

        # self.addWidget(self.btn_bold, 2, 0, 1, 1)
        # self.addWidget(self.btn_italic, 2, 1, 1, 1)
        # self.addWidget(self.btn_underline, 2, 2, 1, 1)
        # self.addWidget(self.btn_font, 2, 3, 1, 1)

        for i in range(11):
            self.setColumnStretch(i, 2)

        self.setRowStretch(0, 10)
        self.setRowStretch(1, 1)

    def reset(self):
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

    def set_now_weather(self, event):
        if event:
            self.temp_weather = self.edt_weather.text()
            self.edt_weather.setText("오늘날씨")
            self.edt_weather.setEnabled(False)
        else:
            self.edt_weather.setText(self.temp_weather)
            self.edt_weather.setEnabled(True)


class InfoBar(QStatusBar):
    def __init__(self) -> None:
        super(InfoBar, self).__init__()

        self.info_icon = QLabel()
        self.text_info = QLabel("0자")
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
        self.setFixedHeight(20)


class AbstractLayerWidget(QWidget):
    def __init__(self):
        super(AbstractLayerWidget, self).__init__()

        self.layout_ = QVBoxLayout(self)

        self.layout_.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout_.setContentsMargins(0, 0, 0, 0)

        self.setLayout(self.layout_)


class EmptyLayerWidget(AbstractLayerWidget):
    def __init__(self):
        super(EmptyLayerWidget, self).__init__()

        self.btn_new_file = QPushButton("새 일기")
        # self.btn_new_file = QPushButton("새 일기")
        self.btn_search = QPushButton("검색")

        self.btn_new_file.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        self.btn_search.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )

        self.layout_.addWidget(self.btn_new_file)
        self.layout_.addWidget(self.btn_search)


class ViewerLayerWidget(AbstractLayerWidget):
    def __init__(self):
        super(ViewerLayerWidget, self).__init__()

        self.viewer = QTextBrowser()
        self.toolbar = ViewToolbar()
        self.layout_.addLayout(self.toolbar)
        self.layout_.addWidget(self.viewer)

        self.layout_.setStretchFactor(self.toolbar, 0)
        self.layout_.setStretchFactor(self.viewer, 1)


class EditorLayerWidget(AbstractLayerWidget):
    def __init__(self):
        super(EditorLayerWidget, self).__init__()

        self.editor = QTextEdit()
        self.toolbar = EditToolBar()

        self.layout_.addLayout(self.toolbar)
        self.layout_.addWidget(self.editor)

    def reset(self):
        self.toolbar.reset()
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
        self.layout_.setContentsMargins(0, 0, 0, 0)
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

    def count_character(self, layer):
        text = layer.toPlainText()
        len_char = len(text)
        len_line = text.count("\n") + bool(len_char)
        self.infobar.text_info.setText(f"{len_char}자")
        self.infobar.line_info.setText(f"{len_line}줄")

    def goto_editor(self):
        self.set_layer(self.LAYER_EDITOR)

    def set_layer(self, layer_index: int) -> None:
        self.stack_layout.setCurrentIndex(layer_index)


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

    def data(self, index, role=0):
        try:
            # Qt 6의 Scoped Enum 관례에 따라 Qt.ItemDataRole.DisplayRole 사용을 권장합니다.
            if role == Qt.ItemDataRole.DisplayRole and not self.isDir(index):
                file_path = self.filePath(index)
                if os.path.exists(file_path):
                    mtime = os.path.getmtime(file_path)
                    if index.column() == 1:
                        return unix_time_formatter(mtime)
                    elif index.column() == 2:
                        return mtime
                    elif index.column() == 3:
                        return self.__file_type(file_path)

            return super().data(index, role)
        except (FileNotFoundError, OSError):
            return None

    def headerData(self, section, orientation, role=0):
        if section == 1 and role == Qt.ItemDataRole.DisplayRole:
            return "Date"
        elif section == 2 and role == Qt.ItemDataRole.DisplayRole:
            return "Timestamp"
        elif section == 3 and role == Qt.ItemDataRole.DisplayRole:
            return "File type"
        return super().headerData(section, orientation, role)


class FileTreeMenu(QMenu):
    def __init__(self):
        super(FileTreeMenu, self).__init__()

        self.addAction("딸깍")
        self.addAction("딸깍딸깍")


class FileTree(QTreeView):
    modelChanged = Signal(bool)

    def __init__(self):
        super(FileTree, self).__init__()

        self.model_ = CustomFileSystemModel()
        self.sorting_model = NumberSortModel()
        self.init_model(r"C:\Users\sadif\OneDrive\바탕 화면\AID project")

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setHeaderHidden(True)

        self.setBaseSize(350, 100)
        self.setColumnWidth(0, 260)
        self.setColumnWidth(1, 80)

        self.setMinimumWidth(250)
        self.setMaximumWidth(450)

        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.open_menu)

    def open_menu(self, position):
        print(self.selectedIndexes)
        print(position)

        indexes = self.selectedIndexes()
        if len(indexes) > 0:
            level = 0
            index = indexes[0]
            while index.parent().isValid():
                index = index.parent()
                level += 1

        menu = FileTreeMenu()
        menu.exec(QCursor.pos())

    def index_from_proxy(self, index):
        return self.sorting_model.mapToSource(index)

    def file_path(self, index):
        proxy_index = self.index_from_proxy(index)
        return self.model_.filePath(proxy_index)

    def init_model(self, path):
        if path is None:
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
        self.btn_edit = QPushButton("메뉴")

        button_layout.addWidget(self.btn_edit)
        button_layout.addStretch()

        self.addLayout(info_layout)
        self.addLayout(button_layout)

    def set_music(self, music_title="", music_artist="", music_id=""):
        if music_title == "":
            self.player.set_music_info("추천된 음악이 없습니다", "---")
            self.player.set_player("")
        else:
            self.player.set_music_info(music_title, music_artist)
            self.player.set_player(music_id)
        self.player.setEnabled(self.player.is_available)


class MusicPlayer(QWidget):
    def __init__(self):
        super(MusicPlayer, self).__init__()

        layout = QHBoxLayout()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.player = QWebEngineView()
        self.player.page().settings().setAttribute(
            QWebEngineSettings.PlaybackRequiresUserGesture, False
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
        self.music_slider.setOrientation(Qt.Horizontal)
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

        # self.btn_reset.clicked.connect(self.pause)

        self.play_timer = QTimer()

        self.is_slider_clicked = False

        # self.music_slider.sliderMoved()

        layout.addWidget(self.player)
        layout.addLayout(title_layout)
        self.setLayout(layout)

    def init_icons(self, Icons):
        self.btn_play.setIcon(Icons.PLAYER_PLAY)
        self.btn_reset.setIcon(Icons.PLAYER_STOP)
        self.btn_link.setIcon(Icons.PLAYER_OUTLINK)


if __name__ == "__main__":
    import icons

    """
    
    @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@

    !!             스타일시트 테스트용        !!!
    
    @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
    
    """

    from PySide6.QtWidgets import QApplication

    app = QApplication()
    with open(
        r"C:\Users\sadif\OneDrive\문서\CODE\Python\Capstone Project\source\style.css",
        "r",
    ) as sheet:
        app.setStyleSheet(sheet.read())

    Icons = icons.Icons()

    window = MainWindow()
    window.init_icons(Icons)
    window.STACK.set_layer(2)
    window.FILE_TREE.model.setIconProvider(icons.CustomIconProvider(Icons))

    window.show()
    app.exec()

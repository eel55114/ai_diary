from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QSizePolicy,
    QWidget,
)
from widgets import MainSplitter, MenuBar


class MainWindow(QMainWindow):
    def __init__(self, thread):
        super(MainWindow, self).__init__()
        self.thread = thread

        self.setWindowTitle("AI 일기장")
        self.resize(1000, 600)

        self.__init_variables()
        self.setting_window = None

        layout = QHBoxLayout()

        self.menu = MenuBar()
        layout.addWidget(self.menu)
        layout.addWidget(self.SPLIT)

        widget = QWidget()
        widget.setLayout(layout)
        widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.FILE_TREE.modelChanged.connect(self.block_buttons)
        self.SPLIT.splitterMoved.connect(self.splitter_moved)

        self.menu.btn_fold.clicked.connect(self.fold_file_tree)

        self.setCentralWidget(widget)

    def __init_variables(self):
        self.SPLIT = MainSplitter()
        self.FILE_TREE = self.SPLIT.file_tree
        self.STACK = self.SPLIT.stack
        self.EDITOR = self.STACK.editor
        self.VIEWER = self.STACK.viewer
        self.EDITOR_TOOLBAR = self.EDITOR.toolbar
        self.VIEWER_TOOLBAR = self.VIEWER.toolbar
        self.VIEWER_TOOLBAR.player.player.setHtml("")

    def set_root_dir(self, path=None):
        self.root_dir = path
        self.FILE_TREE.init_model(path)

    def init_icons(self, icons):
        self.ICON = icons
        self.menu.init_icons(icons)
        self.STACK.init_icons(icons)
        self.setWindowIcon(icons.LOGO)

    def block_buttons(self, model_state):
        if model_state:
            self.menu.btn_write_new.setDisabled(False)
        else:
            self.menu.btn_write_new.setDisabled(True)

    def splitter_moved(self):
        if self.SPLIT.sizes()[0]:
            self.menu.btn_fold.setChecked(False)
            return
        else:
            self.split_size = 250
            self.menu.btn_fold.setChecked(True)

    def fold_file_tree(self):
        if self.menu.btn_fold.isChecked():
            self.split_size = self.SPLIT.sizes()[0]
            self.SPLIT.setSizes([0, 1])
        else:
            self.SPLIT.setSizes([self.split_size, 1])

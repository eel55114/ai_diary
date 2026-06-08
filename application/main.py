import json
from ctypes import windll
from os import mkdir
from os.path import abspath, dirname, isdir, isfile
from os.path import join as pathjoin
from random import choices

import theme
from initialize_window import InitWindow
from loading import Loading_window
from main_window import MainWindow
from PySide6.QtCore import QEventLoop, QThreadPool, Slot
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QApplication
from runnable import GetKeyword, GetMusicInfo, GetMusicList, GetWeather, WriteFile
from setting_window import SettingsWindow
from tools import DiaryFile, DiaryMetadata, Modal, ServerManager
from widgets import EditToolBar, MainStackWidget


class APP:
    def __init__(self):
        self.app = QApplication()
        loading_window = Loading_window()

        self.thread = QThreadPool()
        self.path = dirname(abspath(__file__))
        self.source_path = pathjoin(self.path, "source")

        self.settings = {
            "server": "",
            "initialized": False,
            "is_dark": False,
            "root_directory": "",
            "api_key": None,
            "location": 0,
        }
        self.init_settings()
        self.thread.start(self.app.setPalette(open_palette(self.THEME.PALETTE)))

        self.server = ServerManager(self.settings["server"], self.settings["api_key"])

        self.window = MainWindow(self.thread)
        self.window.set_root_dir(self.settings["root_directory"])
        self.setting_window = SettingsWindow(self.window)

        self.FILE = DiaryFile(self.window)

        self.init_icons(self.THEME)
        self.window.FILE_TREE.model_.setIconProvider(
            theme.CustomIconProvider(self.THEME)
        )

        self.window.menu.btn_settings.clicked.connect(self.open_settings)
        self.setting_window.btn_save.clicked.connect(self.close_setting_window)
        self.setting_window.btn_api_key.clicked.connect(self.verify_key)

        self.window.VIEWER_TOOLBAR.btn_menu.clicked.connect(self.display_viewmenu)
        self.window.FILE_TREE.doubleClicked.connect(self.item_selected)
        self.window.EDITOR_TOOLBAR.btn_save.clicked.connect(lambda: self.save(0))
        self.window.EDITOR_TOOLBAR.btn_confirm.clicked.connect(self.confirm)
        self.window.EDITOR_TOOLBAR.edt_date.dateChanged.connect(self.findWeather)
        self.window.EDITOR_TOOLBAR.btn_close.clicked.connect(
            lambda: self.read_file(self.FILE.path)
        )

        self.window.STACK.editor.editor.textChanged.connect(
            lambda: self.count_character(self.window.STACK.editor.editor)
        )
        self.window.STACK.viewer.viewer.textChanged.connect(
            lambda: self.count_character(self.window.STACK.viewer.viewer)
        )

        self.window.menu.btn_write_new.clicked.connect(self.create_file)

        if not self.settings["initialized"]:
            init = InitWindow(theme.Themes())
            loop = QEventLoop()
            init.loop = loop
            loading_window.close()
            loop.exec()
            settings = init.settings
            self.apply_settings(settings)

        self.is_length_warn = False
        loading_window = None
        self.window.show()
        self.app.exec()

    @Slot()
    def count_character(self, text_object):
        text = text_object.toPlainText()
        len_char = len(text)
        len_line = text.count("\n") + bool(len_char)
        self.window.STACK.infobar.text_info.setText(f"{len_char}자")
        self.window.STACK.infobar.line_info.setText(f"{len_line}줄")

        was_warn = self.window.STACK.infobar.text_info.property("is_warn")

        if not self.settings["api_key"] and (len_char > 1500):
            self.is_length_warn = True
            self.is_warn = "yes"
        else:
            self.is_length_warn = False
            self.is_warn = "no"

        if was_warn != self.is_warn:
            self.window.STACK.infobar.text_info.setProperty("is_warn", self.is_warn)
            self.window.STACK.infobar.text_info.style().polish(
                self.window.STACK.infobar.text_info
            )
            self.window.STACK.infobar.text_info.update()

    def init_icons(self, icons):
        self.window.init_icons(icons)
        self.setting_window.init_icons(icons)

    def open_settings(self):
        self.setting_window.text_directory.setText(self.settings["root_directory"])
        self.setting_window.cb_location.setCurrentIndex(
            self.setting_window.location_id.index(self.settings["location"])
        )
        self.setting_window.text_api_key.setText(self.settings["api_key"])
        self.setting_window.cb_theme.setCurrentIndex(self.settings["is_dark"])
        self.setting_window.show()

    def init_settings(self):
        self.load_settings()
        if self.settings["is_dark"]:
            self.THEME = theme.Themes().DARK
            self.app.setStyleSheet(self.THEME.SHEET)
        else:
            self.THEME = theme.Themes().LIGHT
            self.app.setStyleSheet(self.THEME.SHEET)

    def close_setting_window(self):
        changed_settings = self.setting_window.save_settings()
        self.setting_window.btn_save.setDisabled(True)
        self.apply_settings(changed_settings)

    def apply_settings(self, settings):
        for key, value in settings.items():
            self.settings[key] = value
            if key == "root_directory":
                self.window.set_root_dir(self.settings["root_directory"])
            elif key == "api_key":
                self.server.key = value

        if "root_directory" in settings:
            path = self.settings["root_directory"]
            if not isdir(path):
                mkdir(path)
            self.window.set_root_dir(path)
        if "api_key" in settings:
            self.server.key = settings["api_key"]
        if "is_dark" in settings:
            if self.settings["is_dark"]:
                self.THEME = theme.Themes().DARK
                self.app.setStyleSheet(self.THEME.SHEET)
            else:
                self.THEME = theme.Themes().LIGHT
                self.app.setStyleSheet(self.THEME.SHEET)
            self.init_icons(self.THEME)
        if "api_key" in settings:
            self.server.key = self.settings["api_key"]

        self.dump_settings()

    def load_settings(self):
        if isfile(pathjoin(self.source_path, "settings.json")):
            with open(
                pathjoin(self.source_path, "settings.json"), "r", encoding="utf-8"
            ) as file:
                self.settings = json.load(file)
        else:
            if not isfile(self.source_path):
                mkdir(self.source_path)
            self.settings = {
                "server": "http://yTiMzB5p.iptime.org:36178",
                "initialized": 0,
                "is_dark": 0,
                "root_directory": "",
                "api_key": None,
                "location": 0,
            }
            self.dump_settings()

    def dump_settings(self):
        with open(
            pathjoin(self.source_path, "settings.json"), "w", encoding="utf-8"
        ) as file:
            json.dump(self.settings, file)

    def findWeather(self):
        QDate = self.window.EDITOR_TOOLBAR.edt_date.date()
        date = QDate.toString("yyyyMMdd")

        worker = GetWeather(date, self.settings["location"])
        worker.signals.finished.connect(self.add_weather)

        self.thread.start(worker)

    def confirm(self):
        if not Modal(self.window).file_analysis(1):
            self.save(1)

    def get_metadata_from_editor(self):
        title = self.window.EDITOR_TOOLBAR.edt_title.text()
        content = self.window.EDITOR.editor.toPlainText()
        date = self.window.EDITOR_TOOLBAR.edt_date.date()
        date = date.toString("yyyy-MM-dd")
        weather = self.window.EDITOR_TOOLBAR.edt_weather.text()

        metadata = DiaryMetadata()

        metadata.tag["title"] = title
        metadata.tag["date"] = date
        metadata.tag["weather"] = weather

        return [content, metadata]

    def save(self, is_confirm, is_editing=True):
        if is_editing:
            content, metadata = self.get_metadata_from_editor()

            self.FILE.metadata.tag["title"] = metadata.tag["title"]
            self.FILE.metadata.tag["date"] = metadata.tag["date"]
            self.FILE.metadata.tag["weather"] = metadata.tag["weather"]

            target_file = {
                "dir": self.settings["root_directory"],
                "file_name": metadata.tag["title"],
                "extension": self.FILE.extension,
            }

        else:
            content = self.FILE.read()

            target_file = {
                "dir": self.settings["root_directory"],
                "file_name": self.FILE.metadata.tag["title"],
                "extension": self.FILE.extension,
            }

        if is_confirm:
            target_file["extension"] = ".aic"

        self.FILE.save(target_file, content)

        if is_confirm:
            self.FILE.mode = "read"
            self.read_file(self.FILE.path)
            self.get_analysis(self.FILE.path)
            QApplication.processEvents()

    @Slot()
    def verify_key(self):
        response = self.server.verify_key(self.setting_window.text_api_key.text())
        if response.status_code == 204:
            text = "사용 가능한 API Key입니다."
        elif response.status_code == 401:
            text = "유효하지 않은 API Key입니다."
        else:
            text = "서버가 응답하지 않습니다. 잠시 후 다시 시도해 주세요."
        self.setting_window.result_api_key.setText(text)

    @Slot(str)
    def add_weather(self, weather):
        self.window.EDITOR_TOOLBAR.auto_weather = weather
        if self.window.EDITOR_TOOLBAR.chk_weather.isChecked():
            self.window.EDITOR_TOOLBAR.edt_weather.setText(weather)

    @Slot(str, list)
    def add_keyword(self, path, keywords):
        worker = WriteFile(path, keywords=keywords)
        worker.signals.finished.connect(self.get_music_list)
        worker.signals.error.connect(self.fail_analysis)

        self.thread.start(worker)

    def refresh_viewer(self, path):
        if (
            (self.window.STACK.stack_layout.currentIndex() == 1)
            and (self.FILE.path == path)
            and (self.FILE.mode == "read")
        ):
            self.read_file(path)

    @Slot(str, list)
    def add_music(self, path, music_info):
        worker = WriteFile(path, music_info=music_info)
        worker.signals.finished.connect(self.refresh_viewer)
        worker.signals.error.connect(self.fail_analysis)

        self.thread.start(worker)

    def fail_analysis(self, path, status_code):
        Modal(self.window).fail_analysis(path, status_code)

    def get_music_info(self, path, music_list):
        weights = [i[1] ** 2 for i in music_list]
        music_id = choices(music_list, weights, k=1)[0][0]

        worker = GetMusicInfo(music_id, path, self.server)
        worker.signals.result.connect(self.add_music)
        worker.signals.error.connect(self.fail_analysis)

        self.thread.start(worker)

    def get_music_list(self, path):
        worker = GetMusicList(path, self.server)
        worker.signals.result.connect(self.get_music_info)
        worker.signals.error.connect(self.fail_analysis)

        self.thread.start(worker)

    def get_analysis(self, path):
        if self.is_warn == "yes":
            Modal(self.window).length_over_warning()
            return
        worker = GetKeyword(path, self.server)
        worker.signals.result.connect(self.add_keyword)
        worker.signals.error.connect(self.fail_analysis)

        self.thread.start(worker)

    def item_selected(self, index):
        if not self.window.FILE_TREE.model_.isDir(
            self.window.FILE_TREE.index_from_proxy(index)
        ):
            self.read_file(self.window.FILE_TREE.file_path(index))

    def set_current_file(self, path):
        self.FILE.set_current_file(path)

    def read_file(self, path):
        if self.FILE.mode == "write" and Modal(self.window).save_warning():
            return
        else:
            self.FILE.reset("read")
            self.window.STACK.set_layer(MainStackWidget.LAYER_VIEWER)
            self.FILE.set_current_file(path)

            content = self.FILE.read(path)
            meta = self.FILE.metadata

            self.window.VIEWER_TOOLBAR.title.setText(meta.tag["title"])
            self.window.VIEWER.viewer.setText(content)

            self.window.VIEWER_TOOLBAR.weather.setText(meta.tag["weather"])
            self.window.VIEWER_TOOLBAR.date.setText(meta.tag["date"])

            self.window.VIEWER_TOOLBAR.set_music(
                meta.tag["music_title"],
                meta.tag["music_artist"],
                meta.tag["music_link"],
            )

    def set_writing_mode(self):
        if self.FILE.mode == "write" and Modal(self.window).save_warning():
            return
        else:
            self.window.STACK.set_layer(MainStackWidget.LAYER_EDITOR)
            self.FILE.mode = "write"
            self.window.EDITOR.reset()

    def edit_read_file(self):
        self.set_writing_mode()
        self.window.EDITOR_TOOLBAR.chk_date.setChecked(False)
        content = self.FILE.read()
        meta = self.FILE.metadata

        self.window.EDITOR.editor.setText(content)
        self.window.EDITOR_TOOLBAR.edt_title.setText(meta.tag["title"])
        self.window.EDITOR_TOOLBAR.edt_date.setDate(
            EditToolBar().get_QDate(meta.tag["date"])
        )
        self.window.EDITOR_TOOLBAR.edt_weather.setText(meta.tag["weather"])

    def create_file(self):
        self.set_writing_mode()
        self.FILE.reset("write")

    def delete_file(self, path):
        if Modal(self.window).file_delete_warning(path):
            return
        else:
            self.FILE.reset()
            self.window.STACK.set_layer(0)
            self.FILE.delete(path)

    def display_viewmenu(self):
        self.window.VIEWER_TOOLBAR.menu.set_by_file(self.FILE)
        selected = self.window.VIEWER_TOOLBAR.menu.exec(QCursor.pos())
        if selected:
            button = selected.text()
            if button == "삭제":
                self.delete_file(self.FILE.path)
            elif (button == "수정") or (button == "이어서 작성"):
                self.edit_read_file()
            elif button == "음악 다시 찾기":
                self.get_music_list(self.FILE.path)
            elif button == "일기 마치기":
                if not Modal(self.window).file_analysis(1):
                    # print(self.FILE)
                    self.save(1, False)
            elif button == "다시 분석하기":
                if not Modal(self.window).file_analysis(0):
                    self.get_analysis(self.FILE.path)


if __name__ == "__main__":
    windll.shell32.SetCurrentProcessExplicitAppUserModelID("aidiary")
    APP()

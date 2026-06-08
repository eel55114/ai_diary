from PySide6.QtCore import QRunnable, Slot, Signal
from tools import *

class WorkerSignal(QObject):
    finished = Signal(str)
    result = Signal(str, list)
    error = Signal(str, int)

class GetKeyword(QRunnable):
    def __init__(self, path, server):
        super(GetKeyword, self).__init__()
        self.path = path
        self.server = server
        self.signals = WorkerSignal()

    @Slot()
    def run(self):
        file = DiaryFile(None)
        file.set_current_file(self.path)
        content = file.read()
        weather = file.metadata.tag["weather"]
        date = file.metadata.tag["date"]

        if weather:
            content = "날씨:" + weather + "/" + content
        content = "일자:" + date + "/" + content
        try:
            response = self.server.get_keyword(content)
            if response.status_code == 200:
                self.signals.result.emit(file.path, response.json()["keywords"])
            else:
                self.signals.error.emit(self.path, response.status_code)
        except:
            self.signals.error.emit(self.path, 0)

class GetMusicList(QRunnable):
    def __init__(self, path, server):
        super(GetMusicList, self).__init__()
        self.path = path
        self.server = server
        self.signals = WorkerSignal()

    @Slot()
    def run(self):
        file = DiaryFile(None)
        file.set_current_file(self.path)
        content = file.read()
        keywords = file.metadata.tag["keywords"]

        try:
            response = self.server.get_music_list(keywords)
            if response.status_code == 200:
                self.signals.result.emit(file.path, response.json())
            else:
                self.signals.error.emit(self.path, response.status_code)
        except:
            self.signals.error.emit(self.path, 0)

class GetMusicInfo(QRunnable):
    def __init__(self, music_id, path, server):
        super(GetMusicInfo, self).__init__()
        self.music_id = music_id
        self.path = path
        self.server = server
        self.signals = WorkerSignal()

    @Slot()
    def run(self):
        try:
            response = self.server.get_music_info(self.music_id)
            if response.status_code == 200:
                self.signals.result.emit(self.path, response.json()[0])
            else:
                self.signals.error.emit(self.path, response.status_code)
        except:
            self.signals.error.emit(self.path, 0)

class WriteFile(QRunnable):
    def __init__(self, path, keywords=None, music_info=None):
        super(WriteFile, self).__init__()
        self.path = path
        self.keywords = keywords
        self.music_info = music_info
        self.signals = WorkerSignal()

    @Slot()
    def run(self):
        try:
            target_file = DiaryFile(None)
            target_file.set_current_file(self.path)
            content = target_file.read()
            
            if self.keywords:
                target_file.metadata.tag["keywords"] = self.keywords
            elif self.music_info:
                target_file.metadata.tag["music_title"] = self.music_info[0]
                target_file.metadata.tag["music_artist"] = self.music_info[1]
                target_file.metadata.tag["music_link"] = self.music_info[2]

            target_file.edit(content)
            self.signals.finished.emit(self.path)
        except:
            self.signals.error.emit(self.path, 0)

class GetWeather(QRunnable):
    def __init__(self, date, location=None):
        super(GetWeather, self).__init__()
        self.date = date
        self.location = location
        self.signals = WorkerSignal()

    @Slot()
    def run(self):
        if not self.date and not self.location:
            self.signals.finished.emit("정보 없음")
            return
        count = 0
        while count < 5:
            result = ServerManager.get_past_weather(self.date, self.location)
            if result:
                self.signals.finished.emit(result)
                return
            else:
                count += 1
        self.signals.finished.emit("정보 없음")
        return


    
class JustDoIt(QRunnable):
    def __init__(self, func, arg):
        super(JustDoIt, self).__init__()
        self.func = func
        self.arg = arg

    @Slot()
    def run(self):
        self.func(self.arg)
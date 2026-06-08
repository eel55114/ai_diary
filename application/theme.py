from PySide6.QtGui import QIcon
from PySide6.QtCore import QFileInfo, QFile, QTextStream
from PySide6.QtWidgets import QFileIconProvider
import resources


def read_file(path):
    file = QFile(path)
    file.open(QFile.ReadOnly | QFile.Text)
    stream = QTextStream(file)
    result = stream.readAll()
    file.close()
    return result

class LightTheme():
    def __init__(self):
        self.AID = QIcon(r":/file/aid")
        self.AIC = QIcon(r":/file/aic")
        self.SEARCH = QIcon(r":/menu/Bsearch")
        self.CREATE_FILE = QIcon(r":/menu/Bcreate_file")
        self.CREATE_FOLDER = QIcon(r":/menu/Bcreate_folder")
        self.FOLD_EXPLORER = QIcon(r":/menu/Bfold_explorer")
        self.RANDOM_FILE = QIcon(r":/menu/Brandom_file")
        self.FOLDER = QIcon(r":/menu/Bfolder")
        self.SETTINGS = QIcon(r":/menu/Bsettings")
        self.PLAYER_PLAY = QIcon(r":/player/Bplay")
        self.PLAYER_PAUSE = QIcon(r":/player/Bpause")
        self.PLAYER_STOP = QIcon(r":/player/Bstop")
        self.PLAYER_OUTLINK = QIcon(r":/player/Boutlink")
        self.SFOLDER = QIcon(r":/menu/Bsolid_folder")
        self.MENU = QIcon(r":/menu/Bmenu")
        self.LOGO = QIcon(r":/logo/Blogo")
        self.WARNING = QIcon(r":/logo/warning")
        self.SHEET = read_file(":/theme/light")
        self.PALETTE = read_file(":/theme/palette")



class DarkTheme():
    def __init__(self):
        self.AID = QIcon(r":/file/aid")
        self.AIC = QIcon(r":/file/aic")
        self.SEARCH = QIcon(r":/menu/Wsearch")
        self.CREATE_FILE = QIcon(r":/menu/Wcreate_file")
        self.CREATE_FOLDER = QIcon(r":/menu/Wcreate_folder")
        self.FOLD_EXPLORER = QIcon(r":/menu/Wfold_explorer")
        self.RANDOM_FILE = QIcon(r":/menu/Wrandom_file")
        self.FOLDER = QIcon(r":/menu/Wfolder")
        self.SETTINGS = QIcon(r":/menu/Wsettings")
        self.PLAYER_PLAY = QIcon(r":/player/Wplay")
        self.PLAYER_PAUSE = QIcon(r":/player/Wpause")
        self.PLAYER_STOP = QIcon(r":/player/Wstop")
        self.PLAYER_OUTLINK = QIcon(r":/player/Woutlink")
        self.SFOLDER = QIcon(r":/menu/Wsolid_folder")
        self.MENU = QIcon(r":/menu/Wmenu")
        self.LOGO = QIcon(r":/logo/Wlogo")
        self.WARNING = QIcon(r":/logo/warning")
        self.SHEET = read_file(":/theme/dark")
        self.PALETTE = read_file(":/theme/palette")

class Themes():
    def __init__(self):
        self.LIGHT = LightTheme()
        self.DARK = DarkTheme()

class CustomIconProvider(QFileIconProvider):
    def __init__(self, Icons):
        super(CustomIconProvider, self).__init__()
        self.Icons = Icons

    def icon(self, _input):
        if isinstance(_input, QFileInfo):
            if _input.isDir():
                return super().icon(_input)
            elif _input.suffix() == "aid":
                return self.Icons.AID
            elif _input.suffix() == "aic":
                return self.Icons.AIC
            else:
                return QIcon()
        else:
            return QIcon()
        

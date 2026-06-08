import shutil
import xml.etree.ElementTree as ET
from datetime import datetime
from os import remove, utime
from os.path import basename, dirname, isfile, realpath, splitext
from re import compile
from time import localtime, time

from PySide6.QtCore import QObject, QSortFilterProxyModel
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QMessageBox, QPushButton
from requests import get, post


def unix_time_formatter(unix_time: float) -> str:
    time = localtime(abs(int(unix_time)))
    return f"{time.tm_year}/{str(time.tm_mon).zfill(2)}/{str(time.tm_mday).zfill(2)}"


class Modal(QMessageBox):
    def __init__(self, parent):
        super(Modal, self).__init__(parent)
        self.setWindowIcon(parent.ICON.WARNING)

    def file_analysis(self, is_first):
        if is_first:
            self.setWindowTitle("일기 마치기")
            self.setText(
                "일기를 마무리하시겠습니까?\n작성한 내용은 자동으로 분석이 시작됩니다."
            )
        else:
            self.setWindowTitle("일기 다시 분석하기")
            self.setText(
                "정말 일기를 다시 분석하시겠습니까?\n이전에 분석한 키워드와 음악은 사라집니다."
            )

        btn_yes = QPushButton("예")
        btn_yes.setProperty("is_warn", "yes")

        btn_cancle = QPushButton("취소")
        self.addButton(btn_yes, QMessageBox.YesRole)
        self.addButton(btn_cancle, QMessageBox.RejectRole)
        self.setDefaultButton(btn_cancle)

        return self.exec()

    def file_delete_warning(self, file_name):
        self.setWindowTitle("파일 삭제")
        self.setText(f"정말 {file_name} 파일을 삭제하시겠습니까?")
        btn_yes = QPushButton("예")
        btn_yes.setProperty("is_warn", "yes")

        btn_cancle = QPushButton("취소")
        self.addButton(btn_yes, QMessageBox.YesRole)
        self.addButton(btn_cancle, QMessageBox.RejectRole)
        self.setDefaultButton(btn_cancle)

        return self.exec()

    def file_exist_warning(self):
        self.setWindowTitle("다른 이름으로 저장")
        self.setText("동일한 이름의 파일이 이미 존재합니다.")
        self.setInformativeText("기존 파일을 덮어쓰시겠습니까?")
        btn_yes = QPushButton("예")
        btn_yes.setProperty("is_warn", "yes")
        btn_cancle = QPushButton("취소")
        self.addButton(btn_yes, QMessageBox.YesRole)
        self.addButton(btn_cancle, QMessageBox.RejectRole)
        self.setDefaultButton(btn_cancle)

        return self.exec()

    def fail_analysis(self, file_name, status_code):
        self.setWindowTitle("분석 실패")
        self.setText(f"{file_name} 파일을 분석하지 못했습니다.")

        if status_code == 0:
            text = "서버와 연결하지 못했습니다."
        elif status_code == 429:
            text = "오늘의 분석 가능 횟수 3번을 모두 사용했습니다.\n개인용 API Key를 이용하시면 제한 없이 자유롭게 분석하실 수 있습니다."
        elif status_code == 503:
            text = "서버에서 오류가 발생했습니다.\n잠시 후 다시 시도해 주세요."
        elif status_code == 413:
            text = "일기가 너무 깁니다.\n일기는 본문과 날씨 정보를 포함해 1580자까지 분석할 수 있습니다."
        elif status_code == 403:
            text = "서버에서 오류가 발생했습니다.\n"

        self.setInformativeText(text)
        btn_yes = QPushButton("확인")
        self.addButton(btn_yes, QMessageBox.YesRole)

        return self.exec()

    def length_over_warning(self):
        self.setWindowTitle("분량 초과")
        self.setText("개인용 API key가 필요합니다.")
        self.setInformativeText(
            "개인용 API key가 없는 이용자는 1500자 이상의 일기를 분석할 수 없습니다.   \n설정-API key에서 개인용 OpenAI API key를 등록할 수 있습니다."
        )
        btn_yes = QPushButton("확인")
        self.addButton(btn_yes, QMessageBox.YesRole)

        return self.exec()

    def save_warning(self):
        self.setWindowTitle("저장 경고")
        self.setText("저장하지 않은 내용은 사라집니다")
        self.setInformativeText("계속하시겠습니까?")
        btn_yes = QPushButton("예")
        btn_yes.setProperty("is_warn", "yes")
        btn_cancle = QPushButton("취소")
        self.addButton(btn_yes, QMessageBox.YesRole)
        self.addButton(btn_cancle, QMessageBox.RejectRole)
        self.setDefaultButton(btn_cancle)

        return self.exec()


class DiaryMetadata:
    yaml_pattern = compile(r"^---(\n.+?:[\s\S]+?)+?---\n")
    list_pattern = compile(r"\[|\]")

    def __init__(self, file_string=None):
        self.tag = {
            "title": "",
            "date": "",
            "time": "",
            "weather": "",
            "summary": "",
            "keywords": "",
            "music_title": "",
            "music_artist": "",
            "music_link": "",
        }
        self.content_point = 0

        if file_string:
            self.get_metadata(file_string)

    def get_metadata(self, file_string):
        if metadata := DiaryMetadata.yaml_pattern.match(file_string):
            self.content_point = len(metadata.group())
            metadata = metadata.group().split("\n")[1:-1]
            for each_tag in metadata:
                try:
                    value_point = each_tag.find(":")
                    key = each_tag[:value_point].strip()
                    value = each_tag[value_point + 1 :].strip()
                    self.tag[key] = value
                except:
                    continue

            self.tag["keywords"] = self.list_pattern.sub("", self.tag["keywords"])
            if self.tag["keywords"]:
                self.tag["keywords"] = [int(i) for i in self.tag["keywords"].split(",")]

        return self

    def __str__(self) -> str:
        return f"""---
title: {self.tag["title"]}
date: {self.tag["date"]}
time: {self.tag["time"]}
weather: {self.tag["weather"]}
summary: {self.tag["summary"]}
keywords: {self.tag["keywords"]}
music_title: {self.tag["music_title"]}
music_artist: {self.tag["music_artist"]}
music_link: {self.tag["music_link"]}
---
"""


class DiaryFile:
    taboo_chars = compile(r'<>:"\?*/\|\\')

    def __init__(self, parent) -> None:
        self.reset()
        self.parent = parent

    def reset(self, mode: str = None):
        "Mode can be set to the following states: 'write', 'read', None"

        self.path = None
        self.dir = None
        self.file_name = None
        self.extension = ".aid"
        self.metadata = DiaryMetadata()
        self.mode = mode

    def edit(self, content):
        self.write(self.path, content)

    def save(self, target_file_date, content):
        target_name = DiaryFile.taboo_chars.sub("", target_file_date["file_name"])

        target_file = f"{target_file_date['dir']}\\{target_name}"
        current_file = (
            f"{self.dir}\\{self.file_name}" if (self.dir and self.file_name) else None
        )

        save_flag = 0
        move_flag = 0

        if self.is_exist(target_file):
            if (not current_file and not Modal(self.parent).file_exist_warning()) or (
                realpath(current_file) == realpath(target_file)
            ):
                current_file = target_file
                save_flag = 1
            elif (
                current_file != target_file
                and not Modal(self.parent).file_exist_warning()
            ):
                save_flag = 1
                move_flag = 1
            elif current_file == target_file:
                save_flag = 1
        else:
            save_flag = 1
            if current_file != target_file:
                move_flag = 1

        if self.extension != target_file_date["extension"]:
            move_flag = 1

        current_path = f"{current_file}{self.extension}"
        target_path = f"{target_file}{target_file_date['extension']}"

        if save_flag:
            self.write(current_path, content)
            if move_flag:
                self.move(current_path, target_path)

            self.set_current_file(target_path)
        else:
            return

    def path_divider(self, path) -> list:
        if path:
            dir = dirname(path)
            file_name, extension = splitext(basename(path))

            return [dir, file_name, extension]
        else:
            return [None, None, ".aid"]

    def read(self, path=None) -> str:
        if not path:
            path = self.path

        with open(path, "r", encoding="utf-8") as file:
            file_string = file.read()
        self.metadata = DiaryMetadata(file_string)

        return file_string[self.metadata.content_point :]

    def edit_modified_time(self, path, target_time) -> None:
        if type(target_time) is str:
            utime(
                path, (time(), datetime.strptime(target_time, "%Y-%m-%d").timestamp())
            )
        else:
            utime(path, (time(), target_time))

    def write(self, path, content) -> None:
        with open(path, "w", encoding="utf-8") as file:
            file.writelines(str(self.metadata) + content)

        self.edit_modified_time(path, self.metadata.tag["date"])

    def is_exist(self, file_name) -> bool:
        if isfile(f"{file_name}.aid") or isfile(f"{file_name}.aic"):
            return True
        else:
            return False

    def move(self, file_from, file_to):
        shutil.move(file_from, file_to)

    def set_current_file(self, path) -> None:
        self.path = path
        [self.dir, self.file_name, self.extension] = self.path_divider(path)

    @staticmethod
    def delete(path):
        remove(path)

    def __str__(self) -> str:
        return str(
            {
                "path": self.path,
                "dir": self.dir,
                "file_name": self.file_name,
                "extension": self.extension,
                "mode": self.mode,
                "metadata": str(self.metadata),
            }
        )


class Font(QFont):
    def __init__(self, font_size):
        super(Font, self).__init__()
        self.setPointSize(font_size)


class NumberSortModel(QSortFilterProxyModel):
    def filterAcceptsRow(self, source_row, source_parent):
        model = self.sourceModel()
        index = model.index(source_row, 0, source_parent)
        if model.isDir(index) and model.fileName(index)[0] == ".":
            return False
        return True


def open_palette(xml_string):
    import xml.etree.ElementTree as ET

    tree = ET.fromstring(xml_string)

    palette = QPalette()

    state_map = {
        "active": QPalette.Active,
        "inactive": QPalette.Inactive,
        "disabled": QPalette.Disabled,
    }

    for state_element in tree:
        state_str = state_element.tag
        state = state_map.get(state_str, None)

        if state is not None:
            for colorrole_element in state_element.findall("colorrole"):
                role_str = colorrole_element.get("role")
                role = getattr(QPalette, role_str, None)

                if role is not None:
                    brush_element = colorrole_element.find("brush")
                    if brush_element is not None:
                        color_element = brush_element.find("color")
                        if color_element is not None:
                            red = int(color_element.find("red").text)
                            green = int(color_element.find("green").text)
                            blue = int(color_element.find("blue").text)
                            alpha = int(color_element.get("alpha", "255"))
                            color = QColor(red, green, blue, alpha)
                            palette.setColor(state, role, color)

    return palette


class ServerManager(QObject):
    tag_pattern = compile(r"{.+?}")
    past_weather_url = (
        "http://apis.data.go.kr/1360000/AsosDalyInfoService/getWthrDataList"
    )

    def __init__(self, addr, api_key=None):

        super(ServerManager, self).__init__()
        self.server_addr = addr
        self.key = api_key

    def verify_key(self, key):
        return post(self.server_addr + "/validate", json={"key": key})

    def get_keyword(self, text):
        if self.key:
            return post(
                self.server_addr + "/keyword/key",
                json={"user_text": text, "key": self.key},
            )
        else:
            return post(
                self.server_addr + "/keyword/nokey",
                json={"user_text": text, "key": self.key},
            )

    def get_music_list(self, keywords):
        return post(self.server_addr + "/db/list", json={"keywords": keywords})

    def get_music_info(self, music_id):
        return post(self.server_addr + "/db/musicinfo", json={"music_id": music_id})

    @staticmethod
    def get_past_weather(date, location):
        key = r"e2H3+W8u9NiBN/WmvvsOHqauI5fRt2HYLSwHMarvoWITMj8vh9RseDNsZj5K8QmDUJNll4KlerfWCuGCUpjZMQ=="
        weather_type = {
            "비": 0,
            "소나기": 0,
            "안개비": 0,
            "눈": 0,
            "진눈깨비": 0,
            "싸락눈": 0,
            "가루눈": 0,
            "무지개": 0,
            "안개": 0,
            "연무": 0,
            "박무": 0,
            "햇무리": 0,
            "황사": 0,
            "폭풍": 0,
        }

        params = {
            "serviceKey": key,
            "pageNo": "1",
            "numOfRows": "10",
            "dataType": "XML",
            "dataCd": "ASOS",
            "dateCd": "DAY",
            "startDt": date,
            "endDt": date,
            "stnIds": location,
        }
        response = get(ServerManager.past_weather_url, params=params)
        if response.status_code == 200:
            xml = ET.fromstring(response.content)
            if xml.tag == "response":
                icsc = xml.find("body/items/item/iscs")

                if (icsc == None) or (not icsc.text):
                    return "맑음"
                tags = ServerManager.tag_pattern.findall(icsc.text)
                for i in tags:
                    if i[1:-1] in weather_type:
                        weather_type[i[1:-1]] += 1
                top_result = sorted(weather_type.items(), key=lambda x: x[1])[-1]
                if top_result[0] == 0:
                    return "맑음"
                else:
                    return top_result[0]
        return None

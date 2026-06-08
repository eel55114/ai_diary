import sqlite3 


class DataManager():
    def __init__(self) -> None:
        self.db_location = f"{__file__}/source/database.db"

    
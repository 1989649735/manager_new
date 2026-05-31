from PyQt5.QtCore import QObject, pyqtSignal


class SignalBus(QObject):
    _instance = None

    navigate_to_query = pyqtSignal(str)
    data_changed = pyqtSignal()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

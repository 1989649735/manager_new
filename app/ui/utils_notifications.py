from PyQt5.QtCore import Qt
from qfluentwidgets import InfoBar, InfoBarPosition


def show_info_bar(widget, title, content, success=True, duration=3000):
    if widget.window() and hasattr(widget.window(), "show_notification"):
        widget.window().show_notification(title, content, success)
        return

    if success:
        InfoBar.success(
            title=title, content=content,
            orient=Qt.Horizontal, isClosable=True,
            position=InfoBarPosition.TOP, duration=duration, parent=widget,
        )
    else:
        InfoBar.warning(
            title=title, content=content,
            orient=Qt.Horizontal, isClosable=True,
            position=InfoBarPosition.TOP, duration=duration, parent=widget,
        )

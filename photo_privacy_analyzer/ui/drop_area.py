import os

from PyQt5.QtWidgets import QFrame, QLabel, QVBoxLayout
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt

from utils.i18n import tr
from utils.logger import get_logger
from core.exif_reader import IMAGE_EXTENSIONS

log = get_logger()


class DropArea(QFrame):
    def __init__(self, on_file_dropped, on_error):
        super().__init__()
        self.on_file_dropped = on_file_dropped
        self.on_error = on_error
        self.setObjectName("DropArea")
        self.setAcceptDrops(True)
        self.setMinimumSize(320, 220)
        self.original_pixmap = None

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        self.icon_label = QLabel("🖼")
        self.icon_label.setObjectName("PlaceholderIcon")
        self.icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.icon_label)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setScaledContents(False)
        self.image_label.hide()
        layout.addWidget(self.image_label)

        self.hint_label = QLabel(tr("drop_hint"))
        self.hint_label.setObjectName("PreviewLabel")
        self.hint_label.setAlignment(Qt.AlignCenter)
        self.hint_label.setFont(QFont("Segoe UI", 13))
        layout.addWidget(self.hint_label)

        self._loaded_filename = None

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.toLocalFile().lower().endswith(IMAGE_EXTENSIONS):
                    event.acceptProposedAction()
                    self.setObjectName("DropAreaActive")
                    self.style().unpolish(self)
                    self.style().polish(self)
                    return
        event.ignore()

    def dragLeaveEvent(self, event):
        self.setObjectName("DropArea")
        self.style().unpolish(self)
        self.style().polish(self)

    def dropEvent(self, event):
        self.setObjectName("DropArea")
        self.style().unpolish(self)
        self.style().polish(self)
        urls = event.mimeData().urls()
        if not urls:
            return
        file_path = urls[0].toLocalFile()
        if file_path.lower().endswith(IMAGE_EXTENSIONS):
            self.on_file_dropped(file_path)
        else:
            self.on_error(tr("unsupported_format"))

    def show_placeholder(self):
        self.original_pixmap = None
        self._loaded_filename = None
        self.image_label.clear()
        self.image_label.hide()
        self.icon_label.show()
        self.hint_label.setText(tr("drop_hint"))

    def set_image(self, file_path, silent=False):
        def _fail(message_key, **kwargs):
            log.warning("Failed to load image %s: %s", file_path, message_key)
            if not silent:
                self.on_error(tr(message_key, **kwargs))
            return False

        try:
            if not file_path or not os.path.isfile(file_path):
                return _fail("file_not_found")

            if not file_path.lower().endswith(IMAGE_EXTENSIONS):
                return _fail("unsupported_format")

            pixmap = QPixmap(file_path)
            if pixmap.isNull():
                return _fail("invalid_image")

            self.original_pixmap = pixmap
            self._loaded_filename = os.path.basename(file_path)
            self.icon_label.hide()
            self.image_label.show()
            self._render_scaled()
            self.hint_label.setText(self._loaded_filename)
            return True
        except Exception as exc:
            log.exception("Unexpected error loading image %s: %s", file_path, exc)
            if not silent:
                self.on_error(tr("load_failed", error=exc))
            return False

    def retranslate(self):
        if self._loaded_filename:
            self.hint_label.setText(self._loaded_filename)
        else:
            self.hint_label.setText(tr("drop_hint"))

    def _render_scaled(self):
        if self.original_pixmap is None:
            return
        target_w = max(self.width() - 60, 50)
        target_h = max(self.height() - 140, 50)
        scaled = self.original_pixmap.scaled(
            target_w, target_h, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.image_label.setPixmap(scaled)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._render_scaled()

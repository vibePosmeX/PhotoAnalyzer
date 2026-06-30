import os
import json

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFileDialog, QMessageBox, QComboBox, QApplication,
    QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt

from utils.i18n import tr, set_lang, available_languages, get_lang
from utils.config_manager import (
    load_last_language, save_last_language,
    load_last_image_path, save_last_image_path, clear_last_image_path,
)
from utils.logger import get_logger

from core.exif_reader import get_exif_data
from core.privacy_score import compute_privacy_score
from core.metadata_cleaner import strip_metadata
from core.report_builder import build_json_payload, build_report_text

from ui.drop_area import DropArea
from ui.exif_panel import ExifPanel
from ui.score_panel import ScorePanel
from ui.actions_panel import ActionsPanel

log = get_logger()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(100, 100, 900, 700)
        # This is a *real* lower bound: small enough to fit on modest screens,
        # but the content itself lives in a QScrollArea below, so nothing
        # ever has to be squeezed past its own minimum size and overlap.
        self.setMinimumSize(420, 420)
        self.current_image_path = None
        self.last_exif_data = None
        self.last_score_result = None
        set_lang(load_last_language(available_languages()))
        self.init_ui()
        self.retranslate_all()
        self.restore_session()

    def init_ui(self):
        content = QWidget()
        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        top_bar = QHBoxLayout()
        self.title_label = QLabel()
        self.title_label.setObjectName("TitleLabel")
        top_bar.addWidget(self.title_label)
        top_bar.addStretch()

        self.lang_combo = QComboBox()
        self.lang_combo.setObjectName("LangCombo")
        self.lang_combo.addItem("🇬🇧 English", "en")
        self.lang_combo.addItem("🇷🇺 Русский", "ru")
        idx = self.lang_combo.findData(get_lang())
        if idx >= 0:
            self.lang_combo.setCurrentIndex(idx)
        self.lang_combo.currentIndexChanged.connect(self.on_lang_change)
        top_bar.addWidget(self.lang_combo)

        main_layout.addLayout(top_bar)

        self.drop_area = DropArea(self.load_image, self.show_error)
        main_layout.addWidget(self.drop_area)

        self.exif_panel = ExifPanel()
        main_layout.addWidget(self.exif_panel)

        self.score_panel = ScorePanel()
        main_layout.addWidget(self.score_panel)

        self.actions_panel = ActionsPanel(
            self.handle_remove_metadata,
            self.handle_export_report,
            self.handle_copy_json,
        )
        main_layout.addWidget(self.actions_panel)

        button_row = QHBoxLayout()
        button_row.addStretch()
        self.select_button = QPushButton()
        self.select_button.clicked.connect(self.open_file_dialog)
        button_row.addWidget(self.select_button)
        button_row.addStretch()
        main_layout.addLayout(button_row)

        # The window's minimumSize is intentionally smaller than this content's
        # natural size. Rather than letting Qt squeeze widgets below their own
        # minimums (which causes overlapping/clipped UI), the content scrolls
        # once the window gets smaller than it needs to be.
        content.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setWidget(content)

        self.setCentralWidget(scroll_area)



    # ------------------------------------------------------------------
    # Session restore / autosave
    # ------------------------------------------------------------------
    def restore_session(self):
        """Reload the last opened image (if any) when the app starts."""
        try:
            last_path = load_last_image_path()
        except Exception as exc:
            log.exception("Failed to read last session image path: %s", exc)
            return

        if not last_path:
            return

        log.info("Restoring last session image: %s", last_path)
        # Restore silently: if the image fails to load (moved/deleted/corrupted),
        # don't pop an error dialog on startup, just fall back to the empty state.
        self.load_image(last_path, silent_on_failure=True)

    def _persist_current_image(self):
        try:
            save_last_image_path(self.current_image_path)
        except Exception as exc:
            log.exception("Failed to persist last opened image path: %s", exc)

    def _clear_persisted_image(self):
        try:
            clear_last_image_path()
        except Exception as exc:
            log.exception("Failed to clear last opened image path: %s", exc)

    # ------------------------------------------------------------------
    # Language
    # ------------------------------------------------------------------
    def on_lang_change(self):
        code = self.lang_combo.currentData()
        set_lang(code)
        save_last_language(code)
        self.retranslate_all()

    def retranslate_all(self):
        self.setWindowTitle(tr("app_title"))
        self.title_label.setText(tr("app_title"))
        self.select_button.setText(tr("select_image"))
        self.drop_area.retranslate()
        self.exif_panel.retranslate()
        self.score_panel.retranslate()
        self.actions_panel.retranslate()

    # ------------------------------------------------------------------
    # Image loading
    # ------------------------------------------------------------------
    def open_file_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, tr("select_image_dialog"), "",
            "Images (*.jpg *.jpeg *.png *.webp)"
        )
        if file_path:
            self.load_image(file_path)

    def _reset_state(self):
        self.current_image_path = None
        self.last_exif_data = None
        self.last_score_result = None
        self.exif_panel.clear()
        self.score_panel.clear()
        self.actions_panel.set_enabled(False)

    def load_image(self, file_path, silent_on_failure=False):
        try:
            loaded = self.drop_area.set_image(file_path, silent=silent_on_failure)
        except Exception as exc:
            log.exception("Unexpected error while loading image %s: %s", file_path, exc)
            self._reset_state()
            self._clear_persisted_image()
            if silent_on_failure:
                self.drop_area.show_placeholder()
            else:
                self.show_error(tr("unexpected_error", error=exc))
            return

        if not loaded:
            # set_image already reported the specific error via on_error,
            # unless we're silently restoring a session.
            self._reset_state()
            self._clear_persisted_image()
            return

        try:
            exif_data = get_exif_data(file_path)
            score_result = compute_privacy_score(exif_data)
        except Exception as exc:
            log.exception("Failed to analyze image %s: %s", file_path, exc)
            self._reset_state()
            self._clear_persisted_image()
            self.drop_area.show_placeholder()
            if not silent_on_failure:
                self.show_error(tr("unexpected_error", error=exc))
            return

        self.current_image_path = file_path
        self.last_exif_data = exif_data
        self.last_score_result = score_result
        self.exif_panel.update_data(exif_data)
        self.score_panel.update_score(score_result)
        self.actions_panel.set_enabled(True)
        self._persist_current_image()

    def show_error(self, message):
        self.drop_area.show_placeholder()
        self._reset_state()
        self._clear_persisted_image()
        QMessageBox.critical(self, tr("error_title"), message)

    # ------------------------------------------------------------------
    # Actions: remove metadata / export report / copy JSON
    # ------------------------------------------------------------------
    def handle_remove_metadata(self):
        if not self.current_image_path:
            QMessageBox.warning(self, tr("error_title"), tr("no_image_loaded"))
            return
        try:
            base, ext = os.path.splitext(os.path.basename(self.current_image_path))
            suggested = f"{base}_clean{ext}"
            dst_path, _ = QFileDialog.getSaveFileName(
                self, tr("remove_metadata_save_title"), suggested,
                "Images (*.jpg *.jpeg *.png *.webp)"
            )
            if not dst_path:
                return
            strip_metadata(self.current_image_path, dst_path)
            QMessageBox.information(
                self, tr("actions_title"),
                tr("remove_metadata_success", path=dst_path)
            )
        except (OSError, RuntimeError, FileNotFoundError) as exc:
            log.error("Remove metadata failed for %s: %s", self.current_image_path, exc)
            QMessageBox.critical(
                self, tr("error_title"),
                tr("remove_metadata_failed", error=exc)
            )
        except Exception as exc:
            log.exception("Unexpected error removing metadata: %s", exc)
            QMessageBox.critical(
                self, tr("error_title"),
                tr("remove_metadata_failed", error=exc)
            )

    def handle_export_report(self):
        if not self.current_image_path or self.last_exif_data is None:
            QMessageBox.warning(self, tr("error_title"), tr("no_image_loaded"))
            return
        try:
            base = os.path.splitext(os.path.basename(self.current_image_path))[0]
            suggested = f"{base}_privacy_report.txt"
            dst_path, _ = QFileDialog.getSaveFileName(
                self, tr("export_report_save_title"), suggested,
                "Text Files (*.txt);;JSON Files (*.json)"
            )
            if not dst_path:
                return

            if dst_path.lower().endswith(".json"):
                payload = build_json_payload(
                    self.current_image_path, self.last_exif_data, self.last_score_result
                )
                with open(dst_path, "w", encoding="utf-8") as f:
                    json.dump(payload, f, ensure_ascii=False, indent=2)
            else:
                text = build_report_text(
                    self.current_image_path, self.last_exif_data, self.last_score_result
                )
                with open(dst_path, "w", encoding="utf-8") as f:
                    f.write(text)

            QMessageBox.information(
                self, tr("actions_title"),
                tr("export_report_success", path=dst_path)
            )
        except OSError as exc:
            log.error("Export report failed: %s", exc)
            QMessageBox.critical(
                self, tr("error_title"),
                tr("export_report_failed", error=exc)
            )
        except Exception as exc:
            log.exception("Unexpected error exporting report: %s", exc)
            QMessageBox.critical(
                self, tr("error_title"),
                tr("export_report_failed", error=exc)
            )

    def handle_copy_json(self):
        if self.last_exif_data is None:
            QMessageBox.warning(self, tr("error_title"), tr("no_image_loaded"))
            return
        try:
            payload = build_json_payload(
                self.current_image_path, self.last_exif_data, self.last_score_result
            )
            text = json.dumps(payload, ensure_ascii=False, indent=2)
            QApplication.clipboard().setText(text)
            QMessageBox.information(self, tr("actions_title"), tr("copy_json_success"))
        except (TypeError, ValueError) as exc:
            log.error("Failed to serialize JSON payload: %s", exc)
            QMessageBox.critical(
                self, tr("error_title"),
                tr("copy_json_failed", error=exc)
            )
        except Exception as exc:
            log.exception("Unexpected error copying JSON: %s", exc)
            QMessageBox.critical(
                self, tr("error_title"),
                tr("copy_json_failed", error=exc)
            )

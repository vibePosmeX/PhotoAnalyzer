from PyQt5.QtWidgets import QFrame, QLabel, QVBoxLayout, QHBoxLayout
from PyQt5.QtCore import Qt

from utils.i18n import tr


class ScorePanel(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("ScoreCard")
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        self._last_result = None

        self.title_label = QLabel(tr("score_title"))
        self.title_label.setObjectName("ScoreTitle")
        layout.addWidget(self.title_label)

        top_row = QHBoxLayout()
        self.score_number = QLabel("0")
        self.score_number.setObjectName("ScoreNumber")
        top_row.addWidget(self.score_number)

        self.score_max = QLabel(tr("score_of"))
        self.score_max.setObjectName("ExifKey")
        self.score_max.setAlignment(Qt.AlignBottom)
        top_row.addWidget(self.score_max)
        top_row.addStretch()

        self.status_label = QLabel(tr("status_safe"))
        self.status_label.setObjectName("ScoreStatusSafe")
        top_row.addWidget(self.status_label)
        layout.addLayout(top_row)

        self.bar_bg = QFrame()
        self.bar_bg.setObjectName("ScoreBarBg")
        bar_layout = QHBoxLayout(self.bar_bg)
        bar_layout.setContentsMargins(0, 0, 0, 0)
        bar_layout.setSpacing(0)
        self.bar_fill = QFrame()
        self.bar_fill.setObjectName("ScoreBarFillSafe")
        bar_layout.addWidget(self.bar_fill)
        bar_layout.addStretch()
        layout.addWidget(self.bar_bg)

        self.reasons_title = QLabel(tr("reasons_title"))
        self.reasons_title.setObjectName("ReasonsTitle")
        layout.addWidget(self.reasons_title)

        self.reasons_layout = QVBoxLayout()
        self.reasons_layout.setSpacing(2)
        layout.addLayout(self.reasons_layout)
        self._reason_widgets = []

    def _set_reasons(self, reason_keys):
        for w in self._reason_widgets:
            w.setParent(None)
            w.deleteLater()
        self._reason_widgets = []

        if not reason_keys:
            label = QLabel(tr("no_risk"))
            label.setObjectName("ReasonItemSafe")
            self.reasons_layout.addWidget(label)
            self._reason_widgets.append(label)
            return

        for reason_key in reason_keys:
            label = QLabel(f"⚠ {tr(reason_key)}")
            label.setObjectName("ReasonItem")
            label.setWordWrap(True)
            self.reasons_layout.addWidget(label)
            self._reason_widgets.append(label)

    def update_score(self, result):
        self._last_result = result
        score = result.get("score", 0)
        status = result.get("status", "SAFE")
        reason_keys = result.get("reason_keys", [])

        self.score_number.setText(str(score))

        status_text_map = {
            "SAFE": tr("status_safe"),
            "MEDIUM": tr("status_medium"),
            "HIGH": tr("status_high"),
        }
        status_obj_map = {
            "SAFE": "ScoreStatusSafe",
            "MEDIUM": "ScoreStatusMedium",
            "HIGH": "ScoreStatusHigh",
        }
        number_obj_map = {
            "SAFE": "ScoreNumberSafe",
            "MEDIUM": "ScoreNumberMedium",
            "HIGH": "ScoreNumberHigh",
        }
        fill_obj_map = {
            "SAFE": "ScoreBarFillSafe",
            "MEDIUM": "ScoreBarFillMedium",
            "HIGH": "ScoreBarFillHigh",
        }

        self.status_label.setText(status_text_map.get(status, status))
        self.status_label.setObjectName(status_obj_map.get(status, "ScoreStatusSafe"))
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)

        self.score_number.setObjectName(number_obj_map.get(status, "ScoreNumberSafe"))
        self.score_number.style().unpolish(self.score_number)
        self.score_number.style().polish(self.score_number)

        self.bar_fill.setObjectName(fill_obj_map.get(status, "ScoreBarFillSafe"))
        self.bar_fill.style().unpolish(self.bar_fill)
        self.bar_fill.style().polish(self.bar_fill)

        total_width = max(self.bar_bg.width(), 1)
        fill_width = int(total_width * (score / 100))
        self.bar_fill.setFixedWidth(fill_width)
        self.bar_fill.setFixedHeight(12)

        self._set_reasons(reason_keys)

    def clear(self):
        self.update_score({"score": 0, "status": "SAFE", "reason_keys": []})

    def retranslate(self):
        self.title_label.setText(tr("score_title"))
        self.score_max.setText(tr("score_of"))
        self.reasons_title.setText(tr("reasons_title"))
        if self._last_result is not None:
            self.update_score(self._last_result)
        else:
            self.clear()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        total_width = max(self.bar_bg.width(), 1)
        score = int(self.score_number.text() or 0)
        fill_width = int(total_width * (score / 100))
        self.bar_fill.setFixedWidth(fill_width)

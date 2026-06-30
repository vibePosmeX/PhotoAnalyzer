from PyQt5.QtWidgets import QFrame, QLabel, QVBoxLayout, QHBoxLayout, QPushButton
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtCore import Qt, QUrl

from utils.i18n import tr


class ExifPanel(QFrame):
    SECTION_DEFS = [
        ("section_camera", [("camera_model", "field_model"), ("iso", "field_iso"),
                             ("shutter_speed", "field_shutter"), ("aperture", "field_aperture")]),
        ("section_time", [("date_taken", "field_date")]),
        ("section_software", [("software", "field_software")]),
    ]

    def __init__(self):
        super().__init__()
        self.setObjectName("ExifCard")
        self.layout_ = QVBoxLayout(self)
        self.layout_.setSpacing(10)
        self._last_data = None

        self.title_label = QLabel(tr("exif_title"))
        self.title_label.setObjectName("ExifTitle")
        self.layout_.addWidget(self.title_label)

        self.no_exif_label = QLabel(tr("no_exif"))
        self.no_exif_label.setObjectName("NoExifLabel")
        self.layout_.addWidget(self.no_exif_label)

        self.gps_status_label = QLabel()
        self.layout_.addWidget(self.gps_status_label)
        self.gps_status_label.hide()

        self.value_labels = {}
        self.section_widgets = []

        for i, (section_key, fields) in enumerate(self.SECTION_DEFS):
            if i > 0:
                divider = QFrame()
                divider.setObjectName("ExifDivider")
                divider.setFrameShape(QFrame.HLine)
                self.layout_.addWidget(divider)

            section_title = QLabel(tr(section_key))
            section_title.setObjectName("ExifSectionTitle")
            self.layout_.addWidget(section_title)

            section_rows = []
            for key, label_key in fields:
                row = QHBoxLayout()
                key_label = QLabel(tr(label_key))
                key_label.setObjectName("ExifKey")
                key_label.setFixedWidth(120)
                value_label = QLabel("—")
                value_label.setObjectName("ExifValue")
                value_label.setWordWrap(True)
                row.addWidget(key_label)
                row.addWidget(value_label, 1)
                self.layout_.addLayout(row)
                self.value_labels[key] = value_label
                section_rows.append((key_label, label_key, value_label, row))

            self.section_widgets.append((section_title, section_key, section_rows))

        self.location_divider = QFrame()
        self.location_divider.setObjectName("ExifDivider")
        self.location_divider.setFrameShape(QFrame.HLine)
        self.layout_.addWidget(self.location_divider)

        self.location_title = QLabel(tr("section_location"))
        self.location_title.setObjectName("ExifSectionTitle")
        self.layout_.addWidget(self.location_title)

        self.location_rows = []
        for key, label_key in (("latitude", "field_latitude"), ("longitude", "field_longitude")):
            row = QHBoxLayout()
            key_label = QLabel(tr(label_key))
            key_label.setObjectName("ExifKey")
            key_label.setFixedWidth(120)
            value_label = QLabel("—")
            value_label.setObjectName("ExifValue")
            value_label.setWordWrap(True)
            row.addWidget(key_label)
            row.addWidget(value_label, 1)
            self.layout_.addLayout(row)
            self.value_labels[key] = value_label
            self.location_rows.append((key_label, label_key, value_label))

        self.map_button = QPushButton(tr("map_button"))
        self.map_button.setObjectName("MapButton")
        self.map_button.clicked.connect(self._open_in_map)
        self.layout_.addWidget(self.map_button, 0, Qt.AlignLeft)

        self._lat_value = None
        self._lon_value = None

        self.clear()

    def _open_in_map(self):
        if self._lat_value is None or self._lon_value is None:
            return
        url = f"https://www.google.com/maps?q={self._lat_value},{self._lon_value}"
        QDesktopServices.openUrl(QUrl(url))

    def _set_location_visible(self, visible):
        self.location_divider.setVisible(visible)
        self.location_title.setVisible(visible)
        self.map_button.setVisible(visible)
        for key_label, _, value_label in self.location_rows:
            key_label.setVisible(visible)
            value_label.setVisible(visible)

    def update_data(self, data):
        self._last_data = data
        has_exif = bool(data.get("has_exif", False))
        has_gps = bool(data.get("has_gps", False))
        self.no_exif_label.setVisible(not has_exif)

        if has_exif:
            self.gps_status_label.show()
            if has_gps:
                self.gps_status_label.setObjectName("GpsWarning")
                self.gps_status_label.setText(tr("gps_warning"))
            else:
                self.gps_status_label.setObjectName("GpsSafe")
                self.gps_status_label.setText(tr("gps_safe"))
            self.gps_status_label.style().unpolish(self.gps_status_label)
            self.gps_status_label.style().polish(self.gps_status_label)
        else:
            self.gps_status_label.hide()

        for section_title, _, section_rows in self.section_widgets:
            section_title.setVisible(has_exif)
            for key_label, _, value_label, _ in section_rows:
                key_label.setVisible(has_exif)
                value_label.setVisible(has_exif)

        for _, fields in self.SECTION_DEFS:
            for key, _ in fields:
                self.value_labels[key].setText(str(data.get(key) or "—"))

        self._set_location_visible(has_exif and has_gps)
        if has_gps:
            self.value_labels["latitude"].setText(str(data.get("latitude") or "—"))
            self.value_labels["longitude"].setText(str(data.get("longitude") or "—"))
            self._lat_value = data.get("lat_value")
            self._lon_value = data.get("lon_value")
        else:
            self._lat_value = None
            self._lon_value = None

    def clear(self):
        self._last_data = None
        self.no_exif_label.setVisible(True)
        self.gps_status_label.hide()
        self._set_location_visible(False)
        self._lat_value = None
        self._lon_value = None
        for section_title, _, section_rows in self.section_widgets:
            section_title.setVisible(False)
            for key_label, _, value_label, _ in section_rows:
                key_label.setVisible(False)
                value_label.setVisible(False)
        for key, label in self.value_labels.items():
            label.setText("—")

    def retranslate(self):
        self.title_label.setText(tr("exif_title"))
        self.no_exif_label.setText(tr("no_exif"))
        self.map_button.setText(tr("map_button"))
        self.location_title.setText(tr("section_location"))
        for key_label, label_key in [(r[0], r[1]) for r in self.location_rows]:
            key_label.setText(tr(label_key))
        for section_title, section_key, section_rows in self.section_widgets:
            section_title.setText(tr(section_key))
            for key_label, label_key, _, _ in section_rows:
                key_label.setText(tr(label_key))
        if self._last_data is not None:
            self.update_data(self._last_data)
        else:
            self.clear()

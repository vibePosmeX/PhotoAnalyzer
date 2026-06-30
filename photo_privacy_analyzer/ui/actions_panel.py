from PyQt5.QtWidgets import QFrame, QLabel, QVBoxLayout, QHBoxLayout, QPushButton

from utils.i18n import tr


class ActionsPanel(QFrame):
    def __init__(self, on_remove_metadata, on_export_report, on_copy_json):
        super().__init__()
        self.setObjectName("ActionsCard")
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        self.title_label = QLabel(tr("actions_title"))
        self.title_label.setObjectName("ExifTitle")
        layout.addWidget(self.title_label)

        row = QHBoxLayout()
        row.setSpacing(10)

        self.remove_button = QPushButton(tr("remove_metadata"))
        self.remove_button.setObjectName("DangerButton")
        self.remove_button.clicked.connect(on_remove_metadata)
        row.addWidget(self.remove_button)

        self.export_button = QPushButton(tr("export_report"))
        self.export_button.setObjectName("ActionButton")
        self.export_button.clicked.connect(on_export_report)
        row.addWidget(self.export_button)

        self.copy_button = QPushButton(tr("copy_json"))
        self.copy_button.setObjectName("ActionButton")
        self.copy_button.clicked.connect(on_copy_json)
        row.addWidget(self.copy_button)

        layout.addLayout(row)
        self.set_enabled(False)

    def set_enabled(self, enabled):
        self.remove_button.setEnabled(enabled)
        self.export_button.setEnabled(enabled)
        self.copy_button.setEnabled(enabled)

    def retranslate(self):
        self.title_label.setText(tr("actions_title"))
        self.remove_button.setText(tr("remove_metadata"))
        self.export_button.setText(tr("export_report"))
        self.copy_button.setText(tr("copy_json"))

DARK_STYLE = """
QMainWindow {
    background-color: #121212;
}
QWidget {
    background-color: #121212;
    color: #e0e0e0;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}
QLabel#TitleLabel {
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
    padding: 6px 0px;
}
QPushButton {
    background-color: #6200ee;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-weight: 600;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #7c4dff;
}
QPushButton:pressed {
    background-color: #5300d3;
}
QFrame#DropArea {
    background-color: #1e1e1e;
    border-radius: 14px;
    border: 2px dashed #6200ee;
}
QFrame#DropAreaActive {
    background-color: #2a1a4a;
    border-radius: 14px;
    border: 2px dashed #bb86fc;
}
QLabel#PreviewLabel {
    color: #888888;
    font-size: 14px;
}
QLabel#PlaceholderIcon {
    color: #6200ee;
    font-size: 52px;
}
QLabel#ErrorLabel {
    color: #ff6b6b;
    font-size: 13px;
}
QFrame#ExifCard {
    background-color: #1e1e1e;
    border-radius: 12px;
    border: 1px solid #2a2a2a;
}
QLabel#ExifTitle {
    font-size: 15px;
    font-weight: 600;
    color: #bb86fc;
}
QLabel#ExifKey {
    color: #999999;
    font-size: 12px;
}
QLabel#ExifValue {
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
}
QLabel#ExifSectionTitle {
    color: #7c4dff;
    font-size: 12px;
    font-weight: 700;
    padding-top: 4px;
}
QLabel#NoExifLabel {
    color: #888888;
    font-size: 13px;
    font-style: italic;
    padding: 6px 0px;
}
QFrame#ExifDivider {
    background-color: #2a2a2a;
    max-height: 1px;
    min-height: 1px;
}
QLabel#GpsWarning {
    color: #ff6b6b;
    font-size: 13px;
    font-weight: 700;
    padding: 4px 0px;
}
QLabel#GpsSafe {
    color: #4caf50;
    font-size: 13px;
    font-weight: 700;
    padding: 4px 0px;
}
QPushButton#MapButton {
    background-color: #2a1a4a;
    color: #bb86fc;
    border: 1px solid #6200ee;
    border-radius: 8px;
    padding: 6px 14px;
    font-weight: 600;
    font-size: 12px;
}
QPushButton#MapButton:hover {
    background-color: #3a1a6a;
}
QFrame#ScoreCard {
    background-color: #1e1e1e;
    border-radius: 12px;
    border: 1px solid #2a2a2a;
}
QLabel#ScoreTitle {
    font-size: 15px;
    font-weight: 600;
    color: #bb86fc;
}
QLabel#ScoreNumber {
    font-size: 32px;
    font-weight: 800;
}
QLabel#ScoreNumberSafe {
    font-size: 32px;
    font-weight: 800;
    color: #4caf50;
}
QLabel#ScoreNumberMedium {
    font-size: 32px;
    font-weight: 800;
    color: #ffb300;
}
QLabel#ScoreNumberHigh {
    font-size: 32px;
    font-weight: 800;
    color: #f44336;
}
QLabel#ScoreStatusSafe {
    color: #4caf50;
    font-size: 16px;
    font-weight: 700;
}
QLabel#ScoreStatusMedium {
    color: #ffb300;
    font-size: 16px;
    font-weight: 700;
}
QLabel#ScoreStatusHigh {
    color: #f44336;
    font-size: 16px;
    font-weight: 700;
}
QFrame#ScoreBarBg {
    background-color: #2a2a2a;
    border-radius: 6px;
    min-height: 12px;
    max-height: 12px;
}
QFrame#ScoreBarFillSafe {
    background-color: #4caf50;
    border-radius: 6px;
    min-height: 12px;
    max-height: 12px;
}
QFrame#ScoreBarFillMedium {
    background-color: #ffb300;
    border-radius: 6px;
    min-height: 12px;
    max-height: 12px;
}
QFrame#ScoreBarFillHigh {
    background-color: #f44336;
    border-radius: 6px;
    min-height: 12px;
    max-height: 12px;
}
QLabel#ReasonsTitle {
    color: #888888;
    font-size: 12px;
    font-weight: 700;
    padding-top: 6px;
}
QLabel#ReasonItem {
    color: #cccccc;
    font-size: 13px;
    padding: 1px 0px;
}
QLabel#ReasonItemSafe {
    color: #4caf50;
    font-size: 13px;
    font-weight: 600;
}
QComboBox#LangCombo {
    background-color: #1e1e1e;
    border: 1px solid #2a2a2a;
    border-radius: 6px;
    padding: 5px 10px;
    color: #e0e0e0;
    min-width: 150px;
}
QComboBox#LangCombo QAbstractItemView {
    background-color: #1e1e1e;
    color: #e0e0e0;
    selection-background-color: #6200ee;
}
QFrame#ActionsCard {
    background-color: #1e1e1e;
    border-radius: 12px;
    border: 1px solid #2a2a2a;
}
QPushButton#ActionButton {
    background-color: #2a1a4a;
    color: #bb86fc;
    border: 1px solid #6200ee;
    border-radius: 8px;
    padding: 9px 16px;
    font-weight: 600;
    font-size: 13px;
}
QPushButton#ActionButton:hover {
    background-color: #3a1a6a;
}
QPushButton#ActionButton:disabled {
    background-color: #1a1a1a;
    color: #555555;
    border: 1px solid #2a2a2a;
}
QPushButton#DangerButton {
    background-color: #3a1414;
    color: #ff8a8a;
    border: 1px solid #f44336;
    border-radius: 8px;
    padding: 9px 16px;
    font-weight: 600;
    font-size: 13px;
}
QPushButton#DangerButton:hover {
    background-color: #4a1a1a;
}
QPushButton#DangerButton:disabled {
    background-color: #1a1a1a;
    color: #555555;
    border: 1px solid #2a2a2a;
}
QScrollArea {
    border: none;
}
QScrollBar:vertical {
    background: #121212;
    width: 12px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #2a2a2a;
    border-radius: 6px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: #3a3a3a;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}
"""

# MTKClient GUI theme stylesheets

LIGHT_THEME = """
QMainWindow, QDialog, QWidget {
    background-color: #eef3f7;
    color: #102033;
}

QMenuBar, QMenu {
    background-color: #ffffff;
    color: #33465c;
}
QMenuBar::item:selected, QMenu::item:selected {
    background-color: #e8f1f9;
}
QMenu {
    border: 1px solid #d7e2ec;
}

QLabel {
    background-color: transparent;
}

QTabWidget::pane {
    background-color: #ffffff;
    border: 1px solid #d7e2ec;
    border-radius: 14px;
}
QTabBar::tab {
    background-color: #dfe9f2;
    color: #52657d;
    padding: 6px 14px;
    margin-right: 4px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
}
QTabBar::tab:selected {
    background-color: #ffffff;
    color: #102033;
}
QTabBar::tab:hover {
    background-color: #edf4fa;
}

QFrame#brandCard,
QFrame#statusCard,
QFrame#quickStartCard {
    background-color: #ffffff;
    border: 1px solid #d7e2ec;
    border-radius: 20px;
}

QFrame#devicePreviewCard,
QFrame#stepCard1,
QFrame#stepCard2,
QFrame#stepCard3 {
    background-color: #f6f9fc;
    border: 1px solid #dce6ef;
    border-radius: 16px;
}

QFrame#statusDivider {
    color: #d8e2ec;
}

QLabel#appTitleLabel {
    font-size: 26px;
    font-weight: 700;
    color: #102033;
}

QLabel#appSubtitleLabel,
QLabel#brandSummaryLabel,
QLabel#copyrightInfo,
QLabel#quickStartSubtitle,
QLabel#quickStartTipLabel,
QLabel#connectionConfigLabel,
QLabel#phoneDebugInfoTextbox {
    color: #64788f;
}

QLabel#statusSectionLabel,
QLabel#setupSectionLabel,
QLabel#quickStartTitle {
    color: #2c5a7b;
    font-size: 12px;
    font-weight: 700;
}

QLabel#quickStartTitle {
    font-size: 18px;
    color: #102033;
}

QLabel#phoneInfoTextbox {
    color: #102033;
    font-size: 22px;
    font-weight: 700;
}

QLabel#connectionModeLabel {
    background-color: #e8f8f3;
    color: #0c8d66;
    border: 1px solid #b9e8d6;
    border-radius: 14px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 700;
}

QLabel#stepTitle1,
QLabel#stepTitle2,
QLabel#stepTitle3 {
    color: #102033;
    font-size: 15px;
    font-weight: 700;
}

QLabel#stepBody1,
QLabel#stepBody2,
QLabel#stepBody3 {
    color: #5d7087;
}

QLabel#stepNumber1,
QLabel#stepNumber2,
QLabel#stepNumber3 {
    min-width: 34px;
    max-width: 34px;
    min-height: 34px;
    max-height: 34px;
    background-color: #0e9c78;
    color: #ffffff;
    border-radius: 17px;
    font-size: 16px;
    font-weight: 700;
}

QPushButton {
    background-color: #1f7ae0;
    color: #ffffff;
    border: 1px solid #1667bf;
    border-radius: 10px;
    padding: 7px 14px;
}
QPushButton:hover {
    background-color: #3289f0;
}
QPushButton:pressed {
    background-color: #155aa8;
}
QPushButton:disabled {
    background-color: #d8e4f1;
    color: #86a0ba;
    border: 1px solid #c7d7e6;
}
QPushButton#showdebugbtn,
QPushButton#serialportbtn {
    background-color: #edf4fa;
    color: #21527f;
    border: 1px solid #cfe0ee;
}
QPushButton#showdebugbtn:hover,
QPushButton#serialportbtn:hover {
    background-color: #e1edf8;
}

QCheckBox {
    color: #33465c;
    spacing: 8px;
    background-color: transparent;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
}

QPlainTextEdit, QLineEdit {
    background-color: #ffffff;
    color: #102033;
    border: 1px solid #d7e2ec;
    border-radius: 10px;
    selection-background-color: #bfdcff;
}

QScrollArea {
    background-color: #ffffff;
    border: 1px solid #d7e2ec;
    border-radius: 12px;
}
QScrollArea QWidget {
    background-color: #ffffff;
}

QTableWidget, QListWidget {
    background-color: #ffffff;
    color: #102033;
    border: 1px solid #d7e2ec;
    gridline-color: #d7e2ec;
    selection-background-color: #d9ecff;
}
QHeaderView::section {
    background-color: #edf4fa;
    color: #52657d;
    border: 1px solid #d7e2ec;
    padding: 5px;
}

QProgressBar {
    background-color: #dfe8f1;
    color: #102033;
    border: none;
    border-radius: 8px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #0e9c78;
    border-radius: 8px;
}

QScrollBar:vertical {
    background-color: #edf4fa;
    width: 12px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background-color: #b5c7d9;
    min-height: 24px;
    border-radius: 6px;
}
QScrollBar::handle:vertical:hover {
    background-color: #8da5bc;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    background-color: #edf4fa;
    height: 12px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background-color: #b5c7d9;
    min-width: 24px;
    border-radius: 6px;
}
QScrollBar::handle:horizontal:hover {
    background-color: #8da5bc;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QToolButton {
    background-color: #ffffff;
    color: #4d6077;
    border: 1px solid #d7e2ec;
    border-radius: 8px;
}
QToolButton:hover {
    background-color: #edf4fa;
}
"""

DARK_THEME = """
QMainWindow, QDialog, QWidget {
    background-color: #171c24;
    color: #edf3ff;
}

QMenuBar, QMenu {
    background-color: #1e2430;
    color: #b7c4d9;
}
QMenuBar::item:selected, QMenu::item:selected {
    background-color: #273143;
}
QMenu {
    border: 1px solid #334055;
}

QLabel {
    background-color: transparent;
}

QTabWidget::pane {
    background-color: #1b212c;
    border: 1px solid #334055;
    border-radius: 14px;
}
QTabBar::tab {
    background-color: #243040;
    color: #90a2bb;
    padding: 6px 14px;
    margin-right: 4px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
}
QTabBar::tab:selected {
    background-color: #1b212c;
    color: #edf3ff;
}
QTabBar::tab:hover {
    background-color: #2d3b4d;
}

QFrame#brandCard,
QFrame#statusCard,
QFrame#quickStartCard {
    background-color: #1e2531;
    border: 1px solid #303b4d;
    border-radius: 20px;
}

QFrame#devicePreviewCard,
QFrame#stepCard1,
QFrame#stepCard2,
QFrame#stepCard3 {
    background-color: #202938;
    border: 1px solid #344155;
    border-radius: 16px;
}

QFrame#statusDivider {
    color: #2e394c;
}

QLabel#appTitleLabel {
    font-size: 26px;
    font-weight: 700;
    color: #f6fbff;
}

QLabel#appSubtitleLabel,
QLabel#brandSummaryLabel,
QLabel#copyrightInfo,
QLabel#quickStartSubtitle,
QLabel#quickStartTipLabel,
QLabel#connectionConfigLabel,
QLabel#phoneDebugInfoTextbox {
    color: #98a7bd;
}

QLabel#statusSectionLabel,
QLabel#setupSectionLabel,
QLabel#quickStartTitle {
    color: #6fc9ff;
    font-size: 12px;
    font-weight: 700;
}

QLabel#quickStartTitle {
    font-size: 18px;
    color: #edf3ff;
}

QLabel#phoneInfoTextbox {
    color: #f6fbff;
    font-size: 22px;
    font-weight: 700;
}

QLabel#connectionModeLabel {
    background-color: #153b34;
    color: #84f1cb;
    border: 1px solid #255e53;
    border-radius: 14px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 700;
}

QLabel#stepTitle1,
QLabel#stepTitle2,
QLabel#stepTitle3 {
    color: #edf3ff;
    font-size: 15px;
    font-weight: 700;
}

QLabel#stepBody1,
QLabel#stepBody2,
QLabel#stepBody3 {
    color: #9aaac0;
}

QLabel#stepNumber1,
QLabel#stepNumber2,
QLabel#stepNumber3 {
    min-width: 34px;
    max-width: 34px;
    min-height: 34px;
    max-height: 34px;
    background-color: #00b88a;
    color: #ffffff;
    border-radius: 17px;
    font-size: 16px;
    font-weight: 700;
}

QPushButton {
    background-color: #1f7ae0;
    color: #ffffff;
    border: 1px solid #1667bf;
    border-radius: 10px;
    padding: 7px 14px;
}
QPushButton:hover {
    background-color: #3391fb;
}
QPushButton:pressed {
    background-color: #155aa8;
}
QPushButton:disabled {
    background-color: #283240;
    color: #74849a;
    border: 1px solid #344155;
}
QPushButton#showdebugbtn,
QPushButton#serialportbtn {
    background-color: #243040;
    color: #c7d6ea;
    border: 1px solid #344155;
}
QPushButton#showdebugbtn:hover,
QPushButton#serialportbtn:hover {
    background-color: #2c3a4e;
}

QCheckBox {
    color: #c4d1e4;
    spacing: 8px;
    background-color: transparent;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
}

QPlainTextEdit, QLineEdit {
    background-color: #111722;
    color: #dce6f5;
    border: 1px solid #344155;
    border-radius: 10px;
    selection-background-color: #2b83e8;
}

QScrollArea {
    background-color: #1b212c;
    border: 1px solid #344155;
    border-radius: 12px;
}
QScrollArea QWidget {
    background-color: #1b212c;
}

QTableWidget, QListWidget {
    background-color: #111722;
    color: #dce6f5;
    border: 1px solid #344155;
    gridline-color: #344155;
    selection-background-color: #245f9f;
}
QHeaderView::section {
    background-color: #202938;
    color: #b3c3d8;
    border: 1px solid #344155;
    padding: 5px;
}

QProgressBar {
    background-color: #202938;
    color: #edf3ff;
    border: none;
    border-radius: 8px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #00b88a;
    border-radius: 8px;
}

QScrollBar:vertical {
    background-color: #1e2531;
    width: 12px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background-color: #48576d;
    min-height: 24px;
    border-radius: 6px;
}
QScrollBar::handle:vertical:hover {
    background-color: #6b7d95;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    background-color: #1e2531;
    height: 12px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background-color: #48576d;
    min-width: 24px;
    border-radius: 6px;
}
QScrollBar::handle:horizontal:hover {
    background-color: #6b7d95;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QToolButton {
    background-color: #1f2733;
    color: #b7c4d9;
    border: 1px solid #344155;
    border-radius: 8px;
}
QToolButton:hover {
    background-color: #283244;
}
"""

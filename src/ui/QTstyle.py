from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt, QPropertyAnimation
from PySide6.QtWidgets import QGraphicsOpacityEffect, QWidget


def styleSheet():
    return """
    /* macOS 27 flat matte dark design system (no glass, no heavy borders) */
    QMainWindow, QDialog, QMessageBox {
        background-color: #0d0f13;
        color: #eef1f6;
        font-family: ".AppleSystemUIFont", "SF Pro Text", "Helvetica Neue", sans-serif;
        font-size: 13px;
    }

    QWidget {
        color: #e4e8f0;
        font-family: ".AppleSystemUIFont", "SF Pro Text", "Helvetica Neue", sans-serif;
        font-size: 13px;
        selection-background-color: #0a84ff;
        selection-color: #ffffff;
    }

    #centralwidget, #centralWidget, #mainWindowContainer, #leftMenuContainer {
        background-color: #0d0f13;
        border: none;
    }

    /* Sidebar rail */
    #leftMenuSubContainer {
        background-color: #14171e;
        border: 1px solid #202531;
        border-radius: 14px;
    }

    #macSidebarBrand {
        color: #f4f6fa;
        font-size: 14px;
        font-weight: 700;
        letter-spacing: -0.2px;
    }

    #leftMenuSubContainer QPushButton {
        background-color: transparent;
        color: #9aa3b4;
        border: 1px solid transparent;
        border-radius: 9px;
        padding: 6px 10px;
        text-align: left;
        font-size: 13px;
        font-weight: 500;
    }

    #leftMenuSubContainer QPushButton:hover {
        background-color: #1d212c;
        color: #eef1f6;
    }

    #leftMenuSubContainer QPushButton:checked {
        background-color: #1c2a42;
        border: 1px solid #294572;
        color: #60a5fa;
        font-weight: 600;
    }

    #leftMenuSubContainer QPushButton:disabled {
        color: #4f5768;
    }

    /* Live Mac monitor card in sidebar */
    #macSidebarMonitor {
        background-color: #101319;
        border: 1px solid #1f2430;
        border-radius: 10px;
    }

    #macMonitorHeader {
        color: #667085;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.6px;
    }

    #macMonitorMeta {
        color: #98a2b3;
        font-size: 11.5px;
    }

    /* Content pages - transparent wrapper so inner cards stay clean */
    QStackedWidget {
        background-color: transparent;
        border: none;
    }

    #homePage, #procPage, #settingsPage, #downloadPage {
        background-color: transparent;
    }

    /* Elevated matte cards */
    #macCard, #processInfoContainer {
        background-color: #14171e;
        border: 1px solid #202531;
        border-radius: 13px;
    }

    #macSettingRow {
        background-color: transparent;
        border: none;
    }

    #macRowDivider {
        background-color: #1f2430;
        border: none;
        margin-left: 14px;
        margin-right: 14px;
    }

    #macSectionTitle {
        color: #f4f6fa;
        font-size: 15px;
        font-weight: 600;
    }

    #macRowTitle {
        color: #eef1f6;
        font-size: 13px;
        font-weight: 500;
    }

    #macRowSubtitle {
        color: #828b9c;
        font-size: 11.5px;
    }

    #macValueBadge {
        color: #60a5fa;
        font-size: 12.5px;
        font-weight: 600;
    }

    #macPresetBtn {
        background-color: #1c202a;
        color: #d0d7e3;
        border: 1px solid #282e3d;
        border-radius: 8px;
        padding: 4px 10px;
        font-size: 11.5px;
        min-height: 20px;
    }

    #macPresetBtn:hover {
        background-color: #252b38;
        border-color: #3a4459;
        color: #ffffff;
    }

    #infoSubContainer, #previewSubContainer {
        background-color: transparent;
        border: none;
    }

    #previewLabel, #renderOutput {
        background-color: #101218;
        border: 1px solid #1e232e;
        border-radius: 11px;
    }

    /* Home title */
    #label {
        font-size: 24px;
        font-weight: 700;
        color: #f4f6fa;
        letter-spacing: -0.3px;
    }

    /* Labels */
    QLabel {
        color: #dce1ea;
        background-color: transparent;
    }

    QLabel:disabled {
        color: #555e70;
    }

    /* Hairline dividers */
    QFrame[frameShape="4"], QFrame[frameShape="5"] {
        color: #212633;
        background-color: #212633;
        max-height: 1px;
        border: none;
    }

    /* Buttons */
    QPushButton {
        background-color: #1f242f;
        color: #eef1f6;
        border: 1px solid #2b3140;
        border-radius: 8px;
        padding: 5px 12px;
        min-height: 22px;
        font-weight: 500;
    }

    QPushButton:hover {
        background-color: #272d3b;
        border-color: #394256;
    }

    QPushButton:pressed {
        background-color: #1a1e28;
    }

    QPushButton:checked {
        background-color: #0a84ff;
        border-color: #2997ff;
        color: #ffffff;
    }

    QPushButton:disabled {
        background-color: #151820;
        border-color: #1f2430;
        color: #555e70;
    }

    #startRenderButton {
        background-color: #0a84ff;
        border: 1px solid #2997ff;
        color: #ffffff;
        border-radius: 9px;
        font-weight: 600;
        padding: 6px 14px;
    }

    #startRenderButton:hover {
        background-color: #2693ff;
    }

    #killRenderButton, #uninstallAppBtn {
        background-color: #7f1d1d;
        border-color: #991b1b;
        color: #ffffff;
    }

    #killRenderButton:hover, #uninstallAppBtn:hover {
        background-color: #991b1b;
    }

    /* Modern macOS segmented control tabs */
    QTabWidget::pane {
        background-color: #14171e;
        border: 1px solid #202531;
        border-radius: 13px;
        padding: 8px;
        margin-top: 6px;
    }

    QTabBar {
        background-color: #101319;
        border: 1px solid #1e232e;
        border-radius: 10px;
        qproperty-drawBase: 0;
    }

    QTabBar::tab {
        background-color: transparent;
        color: #8b95a7;
        border: none;
        border-radius: 8px;
        padding: 6px 11px;
        margin: 2px;
        font-size: 12px;
        font-weight: 500;
    }

    QTabBar::tab:hover {
        color: #eef1f6;
        background-color: #1b202b;
    }

    QTabBar::tab:selected {
        background-color: #252b38;
        color: #ffffff;
        font-weight: 600;
    }

    /* Recessed matte inputs */
    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
        background-color: #101218;
        color: #eef1f6;
        border: 1px solid #242a37;
        border-radius: 8px;
        padding: 4px 9px;
        min-height: 22px;
    }

    QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {
        border-color: #353e52;
    }

    QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
        border-color: #0a84ff;
    }

    QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled, QComboBox:disabled {
        background-color: #13161d;
        color: #555e70;
        border-color: #1c202b;
    }

    QComboBox {
        padding-right: 26px;
    }

    QComboBox::drop-down {
        subcontrol-origin: padding;
        subcontrol-position: top right;
        border: none;
        width: 24px;
    }

    QComboBox::down-arrow {
        image: url(:/icons/icons/chevron-down.svg);
        width: 13px;
        height: 13px;
    }

    QComboBox QAbstractItemView {
        background-color: #181c24;
        color: #eef1f6;
        border: 1px solid #2b3140;
        border-radius: 8px;
        padding: 4px;
        selection-background-color: #0a84ff;
        selection-color: #ffffff;
        outline: none;
    }

    /* Text blocks & lists */
    QPlainTextEdit, QTextEdit, QListWidget {
        background-color: #101218;
        color: #d6dce6;
        border: 1px solid #1f2430;
        border-radius: 10px;
        padding: 8px;
    }

    QListWidget::item {
        padding: 5px 8px;
        border-radius: 6px;
    }

    QListWidget::item:selected {
        background-color: #0a84ff;
        color: #ffffff;
    }

    /* Sleek macOS-style horizontal sliders */
    QSlider::groove:horizontal {
        height: 4px;
        background: #242a37;
        border-radius: 2px;
    }

    QSlider::sub-page:horizontal {
        background: #0a84ff;
        border-radius: 2px;
    }

    QSlider::handle:horizontal {
        background: #f4f6fa;
        border: 1px solid #94a3b8;
        width: 14px;
        height: 14px;
        margin: -5px 0;
        border-radius: 7px;
    }

    QSlider::handle:horizontal:hover {
        background: #ffffff;
        border-color: #0a84ff;
    }

    /* Clean rounded checkboxes */
    QCheckBox {
        spacing: 8px;
        color: #dce1ea;
        background-color: transparent;
    }

    QCheckBox::indicator {
        width: 17px;
        height: 17px;
        border: 1px solid #3c4558;
        border-radius: 5px;
        background-color: #101218;
    }

    QCheckBox::indicator:hover {
        border-color: #0a84ff;
    }

    QCheckBox::indicator:checked {
        background-color: #0a84ff;
        border-color: #2997ff;
        image: url(:/icons/icons/check.svg);
    }

    /* Slim progress bar */
    QProgressBar {
        background-color: #14171e;
        border: 1px solid #202531;
        border-radius: 8px;
        text-align: center;
        color: #eef1f6;
        font-size: 12px;
        font-weight: 500;
    }

    QProgressBar::chunk {
        background-color: #0a84ff;
        border-radius: 7px;
    }

    /* Minimal scrollbars */
    QScrollArea {
        border: none;
        background-color: transparent;
    }

    QScrollArea > QWidget > QWidget {
        background-color: transparent;
    }

    QScrollBar:vertical {
        background: transparent;
        width: 6px;
        margin: 4px 1px;
    }

    QScrollBar::handle:vertical {
        background: #2c3342;
        border-radius: 3px;
        min-height: 28px;
    }

    QScrollBar::handle:vertical:hover {
        background: #434d63;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }

    QScrollBar:horizontal {
        background: transparent;
        height: 6px;
        margin: 1px 4px;
    }

    QScrollBar::handle:horizontal {
        background: #2c3342;
        border-radius: 3px;
        min-width: 28px;
    }

    QScrollBar::handle:horizontal:hover {
        background: #434d63;
    }

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0px;
    }

    /* Tooltips */
    QToolTip {
        background-color: #1c202a;
        color: #f4f6fa;
        border: 1px solid #2f3647;
        border-radius: 8px;
        padding: 6px 10px;
    }
    """


def Palette():
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(13, 15, 19))
    palette.setColor(QPalette.WindowText, QColor(238, 241, 246))
    palette.setColor(QPalette.Base, QColor(16, 18, 24))
    palette.setColor(QPalette.AlternateBase, QColor(20, 23, 30))
    palette.setColor(QPalette.ToolTipBase, QColor(28, 32, 42))
    palette.setColor(QPalette.ToolTipText, QColor(244, 246, 250))
    palette.setColor(QPalette.Text, QColor(228, 232, 240))
    palette.setColor(QPalette.Button, QColor(31, 36, 47))
    palette.setColor(QPalette.ButtonText, QColor(238, 241, 246))
    palette.setColor(QPalette.Disabled, QPalette.Base, QColor(19, 22, 29))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(85, 94, 112))
    palette.setColor(QPalette.Disabled, QPalette.Button, QColor(21, 24, 32))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(85, 94, 112))
    palette.setColor(QPalette.Disabled, QPalette.Window, QColor(13, 15, 19))
    palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor(85, 94, 112))
    palette.setColor(QPalette.BrightText, QColor(248, 113, 113))
    palette.setColor(QPalette.Link, QColor(10, 132, 255))
    palette.setColor(QPalette.Highlight, QColor(10, 132, 255))
    palette.setColor(QPalette.HighlightedText, Qt.white)
    return palette


def fadeAnimation(qObject: QWidget):
    opacity_effect = QGraphicsOpacityEffect()
    qObject.setGraphicsEffect(opacity_effect)

    animation = QPropertyAnimation(opacity_effect, b"opacity")
    animation.setDuration(200)
    animation.setStartValue(0.3)
    animation.setEndValue(1)
    animation.start()

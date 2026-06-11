# polytv/ui/styles.py





STYLESHEET = """
* {
    font-family: "Segoe UI", "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
}

QMainWindow, QDialog, QWidget {
    background: #0d0d0d;
    color: #d0d0d0;
}

QFrame#sidebar {
    background: #111111;
    border-right: 1px solid #1c1c1c;
}

QFrame#content_wrap {
    background: #0d0d0d;
}

QPushButton#nav_btn {
    background: transparent;
    color: #666;
    border: none;
    border-radius: 7px;
    padding: 9px 14px;
    text-align: left;
    font-size: 13px;
}
QPushButton#nav_btn:hover {
    background: #191919;
    color: #bbb;
}
QPushButton#nav_btn:checked {
    background: #192033;
    color: #4d9ef7;
}

QPushButton#ctrl_btn {
    background: #1c1c1c;
    color: #c0c0c0;
    border: none;
    border-radius: 5px;
    padding: 5px 11px;
    min-height: 26px;
}
QPushButton#ctrl_btn:hover {
    background: #252525;
    color: #e0e0e0;
}
QPushButton#ctrl_btn:pressed {
    background: #141414;
}

QPushButton#primary_btn {
    background: #2563eb;
    color: #fff;
    border: none;
    border-radius: 6px;
    padding: 7px 18px;
    font-weight: 600;
}
QPushButton#primary_btn:hover {
    background: #1d4ed8;
}
QPushButton#primary_btn:pressed {
    background: #1e40af;
}

QPushButton#danger_btn {
    background: #1c1c1c;
    color: #f87171;
    border: 1px solid #2a1a1a;
    border-radius: 5px;
    padding: 5px 11px;
}

QSlider::groove:horizontal {
    height: 3px;
    background: #252525;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #4d9ef7;
    width: 12px;
    height: 12px;
    margin: -5px 0;
    border-radius: 6px;
}
QSlider::sub-page:horizontal {
    background: #4d9ef7;
    border-radius: 2px;
}

QLineEdit#search_bar {
    background: #181818;
    border: 1px solid #272727;
    border-radius: 8px;
    padding: 8px 14px;
    color: #d0d0d0;
    selection-background-color: #2563eb;
}
QLineEdit#search_bar:focus {
    border-color: #2563eb;
    background: #1a1a1a;
}

QTreeWidget {
    background: #111111;
    border: none;
    outline: 0;
    color: #c8c8c8;
    font-size: 13px;
    show-decoration-selected: 1;
}
QTreeWidget::item {
    padding: 5px 6px;
    border-radius: 4px;
}
QTreeWidget::item:hover {
    background: #1a1a1a;
}
QTreeWidget::item:selected {
    background: #192033;
    color: #4d9ef7;
}
QTreeWidget QHeaderView::section {
    background: #141414;
    color: #555;
    border: none;
    border-bottom: 1px solid #1c1c1c;
    padding: 6px 8px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.4px;
}

QListWidget#favorites_list {
    background: #111111;
    border: none;
    outline: 0;
    color: #c8c8c8;
    font-size: 13px;
}
QListWidget#favorites_list::item {
    padding: 6px 6px;
    border-radius: 4px;
}
QListWidget#favorites_list::item:hover {
    background: #1a1a1a;
}
QListWidget#favorites_list::item:selected {
    background: #192033;
    color: #4d9ef7;
}

QScrollBar:vertical {
    background: transparent;
    width: 5px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #2a2a2a;
    border-radius: 3px;
    min-height: 20px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    background: transparent;
    height: 5px;
}
QScrollBar::handle:horizontal {
    background: #2a2a2a;
    border-radius: 3px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

QLabel#app_name {
    font-size: 15px;
    font-weight: 700;
    color: #4d9ef7;
    letter-spacing: 0.3px;
}
QLabel#section_title {
    font-size: 10px;
    font-weight: 700;
    color: #404040;
    letter-spacing: 0.8px;
}
QLabel#channel_name {
    font-size: 15px;
    font-weight: 600;
    color: #e0e0e0;
}
QLabel#channel_meta {
    font-size: 12px;
    color: #555;
}
QLabel#status_live {
    font-size: 11px;
    color: #22c55e;
    font-weight: 600;
}

QVideoWidget#player_container {
    background: #000000;
}
QFrame#controls_bar {
    background: #111111;
    border-top: 1px solid #1c1c1c;
}
QFrame#back_bar {
    background: #111111;
    border-bottom: 1px solid #1c1c1c;
}
QFrame#home_info_card {
    background: #111111;
    border-top: 1px solid #1c1c1c;
}
QFrame#divider {
    background: #1c1c1c;
}

QSplitter::handle {
    background: #1c1c1c;
}
QSplitter::handle:horizontal {
    width: 1px;
}
"""
# polytv/ui/favorites_screen.py
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QVBoxLayout, QWidget,
)

from polytv import favorites as fav_store





_STREAM_ROLE = Qt.UserRole





class FavoritesScreen(QWidget):
    channel_selected = Signal(str, str, str)
    favorites_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 12)
        root.setSpacing(10)

        search_row = QHBoxLayout()
        search_row.setSpacing(8)
        lbl_icon = QLabel("🔍")
        lbl_icon.setFixedWidth(22)
        lbl_icon.setStyleSheet("font-size: 15px; color: #444;")
        self._search = QLineEdit()
        self._search.setObjectName("search_bar")
        self._search.setPlaceholderText("Search favorites...")
        self._search.textChanged.connect(self._populate)
        search_row.addWidget(lbl_icon)
        search_row.addWidget(self._search)
        root.addLayout(search_row)

        self._list = QListWidget()
        self._list.setObjectName("favorites_list")
        self._list.itemClicked.connect(self._on_click)
        root.addWidget(self._list)

        hint = QLabel("Click a channel to play  ·  Use the ★ button to remove from favorites")
        hint.setObjectName("channel_meta")
        hint.setAlignment(Qt.AlignCenter)
        root.addWidget(hint)

    def refresh(self):
        self._populate()

    def _populate(self, query: str = ""):
        self._list.clear()
        q = (query if isinstance(query, str) else self._search.text()).lower().strip()
        
        for entry in fav_store.load():
            title = entry.get("title", "Unknown")
            
            if q and q not in title.lower():
                continue
            
            quality = entry.get("quality", "")
            label = title + (f"  [{quality}]" if quality else "")
            item = QListWidgetItem(f"   {label}")
            item.setData(_STREAM_ROLE, entry)
            self._list.addItem(item)

        if self._list.count() == 0:
            placeholder = QListWidgetItem("No favorites yet")
            placeholder.setFlags(Qt.NoItemFlags)
            placeholder.setForeground(Qt.darkGray)
            self._list.addItem(placeholder)

    def _on_click(self, item: QListWidgetItem):
        entry = item.data(_STREAM_ROLE)
        
        if entry:
            self.channel_selected.emit(
                entry.get("url", ""),
                entry.get("title", ""),
                entry.get("quality", ""),
            )
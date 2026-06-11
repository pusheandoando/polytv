# polytv/ui/browse_screen.py
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QLineEdit, QTreeWidget,
    QTreeWidgetItem, QVBoxLayout, QWidget,
)





_STREAM_ROLE = Qt.UserRole
_STREAMS_ROLE = Qt.UserRole + 1
_LOADED_ROLE = Qt.UserRole + 2





class BrowseScreen(QWidget):
    channel_selected = Signal(str, str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._by_country = {}
        self._countries = {}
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
        self._search.setPlaceholderText("Search countries or channels...")
        self._search.textChanged.connect(self._on_search)
        search_row.addWidget(lbl_icon)
        search_row.addWidget(self._search)
        root.addLayout(search_row)

        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.setColumnCount(1)
        self._tree.setUniformRowHeights(True)
        self._tree.setAnimated(False)
        self._tree.setIndentation(18)
        self._tree.setRootIsDecorated(True)
        self._tree.itemExpanded.connect(self._on_expand)
        self._tree.itemClicked.connect(self._on_click)
        root.addWidget(self._tree)

        hint = QLabel("Click a channel to play")
        hint.setObjectName("channel_meta")
        hint.setAlignment(Qt.AlignCenter)
        root.addWidget(hint)

    def set_data(self, streams: list, channels: list, countries: list):
        ch_map = {c["id"]: c for c in channels}
        self._countries = {c["code"]: c for c in countries}

        by_country: dict[str, list] = {}
        for s in streams:
            if not s.get("url"):
                continue
            cid = s.get("channel") or ""
            ch = ch_map.get(cid, {})
            code = ch.get("country") or "??"
            by_country.setdefault(code, []).append({
                "url": s["url"],
                "title": s.get("title") or ch.get("name") or cid or "Unknown",
                "quality": s.get("quality") or "",
            })
        self._by_country = by_country
        self._populate()

    def _populate(self, query: str = ""):
        tree = self._tree
        tree.setUpdatesEnabled(False)
        tree.clear()

        q = query.lower().strip()
        bold = QFont()
        bold.setWeight(QFont.Weight.DemiBold)
        grey = QColor("#888")

        for code in sorted(
            self._by_country,
            key=lambda c: self._countries.get(c, {}).get("name", c)
        ):
            streams = self._by_country[code]
            co = self._countries.get(code, {})
            country_name = co.get("name", code)
            flag = co.get("flag", "")

            if q:
                visible = [
                    s for s in streams
                    if q in s["title"].lower() or q in country_name.lower()
                ]
            else:
                visible = streams

            if not visible:
                continue

            country_item = QTreeWidgetItem([f"{flag}  {country_name}  ({len(visible)})"])
            country_item.setFlags(Qt.ItemIsEnabled)
            country_item.setFont(0, bold)
            country_item.setForeground(0, grey)
            country_item.setData(0, _STREAMS_ROLE, visible)
            country_item.setData(0, _LOADED_ROLE, False)
            country_item.setChildIndicatorPolicy(
                QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator
            )

            tree.addTopLevelItem(country_item)

            if q:
                self._fill_children(country_item, visible)
                country_item.setExpanded(True)

        tree.setUpdatesEnabled(True)

    def _fill_children(self, parent: QTreeWidgetItem, streams: list):
        parent.takeChildren()
        
        for s in streams:
            label = s["title"]
            
            if s["quality"]:
                label += f"  [{s['quality']}]"
            
            child = QTreeWidgetItem([f"   {label}"])
            child.setData(0, _STREAM_ROLE, s)
            parent.addChild(child)
        parent.setData(0, _LOADED_ROLE, True)
        parent.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.DontShowIndicatorWhenChildless)

    def _on_expand(self, item: QTreeWidgetItem):
        if item.data(0, _LOADED_ROLE):
            return
        
        streams = item.data(0, _STREAMS_ROLE) or []
        self._fill_children(item, streams)

    def _on_click(self, item: QTreeWidgetItem, _col: int):
        s = item.data(0, _STREAM_ROLE)
        if s:
            self.channel_selected.emit(s["url"], s["title"], s["quality"])

    def _on_search(self, text: str):
        self._populate(text)
# polytv/ui/main_window.py
import random
from pathlib import Path
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
    QSplitter, QVBoxLayout, QWidget, QMainWindow,
)

from polytv import router
from polytv import favorites as fav_store
from polytv.ui.styles import STYLESHEET
from polytv.media_engine import MediaEngine
from polytv.ui.browse_screen import BrowseScreen
from polytv.ui.favorites_screen import FavoritesScreen
from polytv.ui.player_widget import PlayerWidget
from polytv.api.client import get_channels, get_countries, get_streams





class _LoaderThread(QThread):
    ready = Signal(list, list, list)
    failed = Signal(str)

    def __init__(self, cache):
        super().__init__()
        self._cache = cache

    def run(self):
        try:
            channels = get_channels(self._cache)
            streams = get_streams(self._cache)
            countries = get_countries(self._cache)
            self.ready.emit(streams, channels, countries)
        except Exception as exc:
            self.failed.emit(str(exc))





class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PolyTV")
        self.setMinimumSize(900, 580)
        self.resize(1280, 780)
        self.setStyleSheet(STYLESHEET)
        self._streams = []
        self._channels = {}
        self._sidebar_visible = True
        self._current_url = None
        self._current_title = ""
        self._current_quality = ""
        self._set_icon()
        self._build_ui()
        self._load_data()

    def _set_icon(self):
        icon_path = Path(__file__).parent.parent / "assets" / "favicon_1024x1024.png"
        
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

    def _build_ui(self):
        root_widget = QWidget()
        self.setCentralWidget(root_widget)
        outer = QHBoxLayout(root_widget)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self._sidebar = self._build_sidebar()
        outer.addWidget(self._sidebar)

        right = QVBoxLayout()
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(0)

        right.addWidget(self._build_top_bar())

        splitter = QSplitter(Qt.Vertical)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet("QSplitter::handle { background: #1c1c1c; }")

        self._player = PlayerWidget(root_widget)
        self._player.channel_browse_requested.connect(self._show_browse)
        splitter.addWidget(self._player)

        self._browse = BrowseScreen()
        self._browse.channel_selected.connect(self._open_channel)
        self._browse.setVisible(False)
        splitter.addWidget(self._browse)

        self._favscreen = FavoritesScreen()
        self._favscreen.channel_selected.connect(self._open_channel)
        self._favscreen.setVisible(False)
        splitter.addWidget(self._favscreen)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 0)
        splitter.setStretchFactor(2, 0)
        self._splitter = splitter

        right.addWidget(splitter, 1)
        right.addWidget(self._build_info_bar())

        outer.addLayout(right, 1)

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(198)
        sidebar.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 20, 12, 16)
        layout.setSpacing(2)

        logo_row = QHBoxLayout()
        logo_row.setSpacing(10)
        icon_path = Path(__file__).parent.parent / "assets" / "favicon_1024x1024.png"
        if icon_path.exists():
            lbl_icon = QLabel()
            px = QPixmap(str(icon_path)).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            lbl_icon.setPixmap(px)
            logo_row.addWidget(lbl_icon)
        lbl_name = QLabel("PolyTV")
        lbl_name.setObjectName("app_name")
        logo_row.addWidget(lbl_name)
        logo_row.addStretch()
        layout.addLayout(logo_row)
        layout.addSpacing(22)

        nav_label = QLabel("MENU")
        nav_label.setObjectName("section_title")
        layout.addWidget(nav_label)
        layout.addSpacing(4)

        self._btn_home = self._nav("Home")
        self._btn_browse_nav = self._nav("Browse")
        self._btn_favs_nav = self._nav("Favorites")
        self._btn_home.clicked.connect(self._hide_panels)
        self._btn_browse_nav.clicked.connect(self._show_browse)
        self._btn_favs_nav.clicked.connect(self._show_favorites)
        layout.addWidget(self._btn_home)
        layout.addWidget(self._btn_browse_nav)
        layout.addWidget(self._btn_favs_nav)
        layout.addStretch()

        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        layout.addSpacing(10)

        self._lbl_status = QLabel("Loading...")
        self._lbl_status.setObjectName("channel_meta")
        self._lbl_status.setAlignment(Qt.AlignCenter)
        self._lbl_status.setWordWrap(True)
        layout.addWidget(self._lbl_status)

        return sidebar

    def _build_top_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("back_bar")
        bar.setFixedHeight(44)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(12, 0, 12, 0)
        bl.setSpacing(10)

        btn_sidebar = QPushButton("☰")
        btn_sidebar.setObjectName("ctrl_btn")
        btn_sidebar.setFixedWidth(36)
        btn_sidebar.setToolTip("Toggle sidebar")
        btn_sidebar.clicked.connect(self._toggle_sidebar)
        bl.addWidget(btn_sidebar)

        bl.addStretch()

        self._lbl_now = QLabel("")
        self._lbl_now.setObjectName("channel_name")
        self._lbl_now.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        bl.addWidget(self._lbl_now)

        return bar

    def _build_info_bar(self) -> QFrame:
        card = QFrame()
        card.setObjectName("home_info_card")
        card.setFixedHeight(80)
        cl = QHBoxLayout(card)
        cl.setContentsMargins(20, 0, 20, 0)
        cl.setSpacing(12)

        info = QVBoxLayout()
        info.setSpacing(3)
        self._lbl_ch_name = QLabel("Waiting for streams...")
        self._lbl_ch_name.setObjectName("channel_name")
        self._lbl_ch_meta = QLabel("")
        self._lbl_ch_meta.setObjectName("channel_meta")
        info.addWidget(self._lbl_ch_name)
        info.addWidget(self._lbl_ch_meta)

        self._btn_fav = QPushButton("Add to Favorites")
        self._btn_fav.setObjectName("ctrl_btn")
        self._btn_fav.setFixedWidth(130)
        self._btn_fav.setEnabled(False)
        self._btn_fav.clicked.connect(self._toggle_favorite)

        btn_reload = QPushButton("Reload")
        btn_reload.setObjectName("ctrl_btn")
        btn_reload.setFixedWidth(72)
        btn_reload.setToolTip("Reload current channel")
        btn_reload.clicked.connect(self._reload_channel)

        btn_next = QPushButton("Random Channel")
        btn_next.setObjectName("primary_btn")
        btn_next.setFixedWidth(140)
        btn_next.clicked.connect(self._play_random)

        cl.addLayout(info, 1)
        cl.addWidget(self._btn_fav, 0, Qt.AlignVCenter)
        cl.addWidget(btn_reload, 0, Qt.AlignVCenter)
        cl.addWidget(btn_next, 0, Qt.AlignVCenter)

        return card

    def _nav(self, text: str) -> QPushButton:
        b = QPushButton(text)
        b.setObjectName("nav_btn")
        b.setCheckable(True)
        b.setAutoExclusive(True)
        b.setCursor(Qt.PointingHandCursor)
        return b

    def _toggle_sidebar(self):
        self._sidebar_visible = not self._sidebar_visible
        self._sidebar.setVisible(self._sidebar_visible)

    def _hide_panels(self):
        self._browse.setVisible(False)
        self._favscreen.setVisible(False)
        self._splitter.setSizes([self._splitter.height(), 0, 0])
        self._btn_home.setChecked(True)

    def _show_browse(self):
        self._favscreen.setVisible(False)
        self._browse.setVisible(True)
        total = self._splitter.height()
        self._splitter.setSizes([total * 6 // 10, total * 4 // 10, 0])
        self._btn_browse_nav.setChecked(True)

    def _show_favorites(self):
        self._browse.setVisible(False)
        self._favscreen.setVisible(True)
        self._favscreen.refresh()
        total = self._splitter.height()
        self._splitter.setSizes([total * 6 // 10, 0, total * 4 // 10])
        self._btn_favs_nav.setChecked(True)

    def _reload_channel(self):
        if self._current_url:
            self._player.play_url(self._current_url, self._current_title)

    def _toggle_favorite(self):
        if not self._current_url:
            return
        
        if fav_store.is_favorite(self._current_url):
            fav_store.remove(self._current_url)
        else:
            fav_store.add({
                "url": self._current_url,
                "title": self._current_title,
                "quality": self._current_quality,
            })
        self._update_fav_button()
        
        if self._favscreen.isVisible():
            self._favscreen.refresh()

    def _update_fav_button(self):
        if self._current_url and fav_store.is_favorite(self._current_url):
            self._btn_fav.setText("Remove Favorite")
        else:
            self._btn_fav.setText("Add to Favorites")

    def _play_random(self):
        if not self._streams:
            return
        
        stream = random.choice(self._streams)
        channel_id = stream.get("channel", "")
        ch = self._channels.get(channel_id, {})
        name = stream.get("title") or ch.get("name") or channel_id
        country = ch.get("country", "")
        quality = stream.get("quality") or ""
        self._update_info(name, country, quality, stream["url"])
        self._player.play_url(stream["url"], name)

    def _open_channel(self, url: str, title: str, quality: str):
        self._update_info(title, "", quality, url)
        self._player.play_url(url, title)
        self._hide_panels()
        self._btn_home.setChecked(True)

    def _update_info(self, name: str, country: str, quality: str, url: str = None):
        self._lbl_ch_name.setText(name)
        self._lbl_ch_meta.setText("  ·  ".join(filter(None, [country, quality])))
        self._lbl_now.setText(name + (f"  [{quality}]" if quality else ""))
        
        if url is not None:
            self._current_url = url
            self._current_title = name
            self._current_quality = quality
            self._btn_fav.setEnabled(True)
            self._update_fav_button()

    def _load_data(self):
        self._loader = _LoaderThread(router.CACHE_DIR)
        self._loader.ready.connect(self._on_ready)
        self._loader.failed.connect(self._on_error)
        self._loader.start()

    def _on_ready(self, streams: list, channels: list, countries: list):
        self._streams = [s for s in streams if s.get("url")]
        self._channels = {c["id"]: c for c in channels}
        self._lbl_status.setText(f"{len(streams):,} streams")
        self._browse.set_data(streams, channels, countries)
        
        if self._streams:
            self._play_random()
        self._btn_home.setChecked(True)

    def _on_error(self, msg: str):
        self._lbl_status.setText(f"Error:\n{msg[:80]}")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_F11:
            if self.isFullScreen():
                self.showNormal()
            else:
                self.showFullScreen()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event):
        MediaEngine.instance().stop()
        super().closeEvent(event)
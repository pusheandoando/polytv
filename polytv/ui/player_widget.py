# polytv/ui/player_widget.py
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
    QSlider, QVBoxLayout, QWidget,
)

from polytv.hls import HLSResolver
from polytv.media_engine import MediaEngine





class _FullscreenOverlay(QWidget):
    closed = Signal()

    def __init__(self, video_widget: QVideoWidget, label: str, parent=None):
        super().__init__(parent, Qt.Window | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_DeleteOnClose, False)
        self.setStyleSheet("background: #000;")
        self.setMouseTracking(True)

        self._video = video_widget
        self._controls_visible = True

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._video, 1)

        self._bar = QWidget()
        self._bar.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
            " stop:0 rgba(0,0,0,0), stop:1 rgba(0,0,0,210));"
        )
        self._bar.setFixedHeight(52)
        bl = QHBoxLayout(self._bar)
        bl.setContentsMargins(14, 0, 14, 0)
        bl.setSpacing(8)

        style = (
            "QPushButton { background: rgba(255,255,255,0.08); color: #d0d0d0;"
            " border: none; border-radius: 5px; padding: 5px 12px; font-size: 13px; }"
            "QPushButton:hover { background: rgba(255,255,255,0.15); }"
        )

        engine = MediaEngine.instance()

        self._btn_mute = QPushButton("🔇" if engine.is_muted() else "🔊")
        self._btn_mute.setStyleSheet(style)
        self._btn_mute.setFixedWidth(36)
        self._btn_mute.clicked.connect(self._toggle_mute)
        bl.addWidget(self._btn_mute)

        self._vol = QSlider(Qt.Horizontal)
        self._vol.setRange(0, 100)
        self._vol.setValue(engine.volume())
        self._vol.setFixedWidth(88)
        self._vol.valueChanged.connect(engine.set_volume)
        bl.addWidget(self._vol)

        self._lbl_status = QLabel("live")
        self._lbl_status.setStyleSheet("color: #888; font-size: 12px;")
        bl.addWidget(self._lbl_status)

        if label:
            lbl_name = QLabel(label)
            lbl_name.setStyleSheet("color: #bbb; font-size: 12px;")
            bl.addWidget(lbl_name, 1)
        else:
            bl.addStretch(1)

        btn_exit = QPushButton("Exit Fullscreen  Esc")
        btn_exit.setStyleSheet(style)
        btn_exit.clicked.connect(self._exit)
        bl.addWidget(btn_exit)

        root.addWidget(self._bar)

        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.setInterval(3000)
        self._hide_timer.timeout.connect(self._hide_controls)
        self._hide_timer.start()

        self.showFullScreen()

    def _toggle_mute(self):
        engine = MediaEngine.instance()
        engine.toggle_mute()
        self._btn_mute.setText("🔇" if engine.is_muted() else "🔊")

    def _hide_controls(self):
        self._bar.hide()
        self.setCursor(Qt.BlankCursor)
        self._controls_visible = False

    def _show_controls(self):
        self._bar.show()
        self.setCursor(Qt.ArrowCursor)
        self._controls_visible = True
        self._hide_timer.start()

    def _exit(self):
        self._hide_timer.stop()
        self.closed.emit()

    def mouseMoveEvent(self, event):
        if not self._controls_visible:
            self._show_controls()
        else:
            self._hide_timer.start()
        super().mouseMoveEvent(event)

    def keyPressEvent(self, event):
        k = event.key()
        if k in (Qt.Key_Escape, Qt.Key_F11, Qt.Key_F):
            self._exit()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event):
        self._hide_timer.stop()
        event.accept()





class PlayerWidget(QWidget):
    channel_browse_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_url = None
        self._resolved_url = None
        self._current_label = ""
        self._retry_count = 0
        self._max_retries = 3
        self._resolver = None
        self._fs_win = None

        self._engine = MediaEngine.instance()
        self._engine.media_status_changed.connect(self._on_media_status)
        self._engine.error_occurred.connect(self._on_error)

        try:
            self._engine.player.bufferProgressChanged.connect(self._on_buffer)
        except (RuntimeError, AttributeError):
            pass

        self._build_ui()
        self._engine.player.setVideoOutput(self._video)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._video = QVideoWidget()
        self._video.setObjectName("player_container")
        self._video.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._video.setMinimumHeight(200)
        root.addWidget(self._video, 1)

        self._video_root_layout = root

        bar = QFrame()
        bar.setObjectName("controls_bar")
        bar.setFixedHeight(44)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(10, 0, 10, 0)
        bl.setSpacing(6)

        self._btn_mute = self._btn("🔊")
        self._btn_mute.setFixedWidth(34)
        self._btn_mute.clicked.connect(self._toggle_mute)

        self._vol = QSlider(Qt.Horizontal)
        self._vol.setRange(0, 100)
        self._vol.setValue(self._engine.volume())
        self._vol.setFixedWidth(88)
        self._vol.valueChanged.connect(self._engine.set_volume)

        self._lbl = QLabel("—")
        self._lbl.setObjectName("channel_meta")

        self._lbl_status = QLabel("")
        self._lbl_status.setObjectName("player_status")
        self._lbl_status.setFixedWidth(96)
        self._lbl_status.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        self._btn_browse = self._btn("Channels")
        self._btn_browse.clicked.connect(self.channel_browse_requested)

        self._btn_fs = self._btn("⛶")
        self._btn_fs.setFixedWidth(34)
        self._btn_fs.setToolTip("Fullscreen  (F11)")
        self._btn_fs.clicked.connect(self.toggle_fullscreen)

        for w in (self._btn_mute, self._vol):
            bl.addWidget(w)
        bl.addWidget(self._lbl, 1)
        bl.addWidget(self._lbl_status)
        bl.addWidget(self._btn_browse)
        bl.addWidget(self._btn_fs)

        root.addWidget(bar)

    def _btn(self, text):
        b = QPushButton(text)
        b.setObjectName("ctrl_btn")
        b.setFixedHeight(30)
        return b

    def play_url(self, url: str, label: str = ""):
        self._engine.player.stop()
        self._current_url = url
        self._resolved_url = None
        self._current_label = label
        self._retry_count = 0
        self._lbl.setText(label or "")
        self._set_status("resolving...")

        if self._resolver is not None:
            try:
                self._resolver.resolved.disconnect()
            except RuntimeError:
                pass
            self._resolver.quit()

        self._resolver = HLSResolver(url, label, self)
        self._resolver.resolved.connect(self._on_resolved)
        self._resolver.start()

    def _on_resolved(self, resolved_url: str, label: str):
        self._resolved_url = resolved_url
        self._set_status("connecting...")
        self._engine.play_url(resolved_url)

    def _on_media_status(self, status):
        MS = QMediaPlayer.MediaStatus
        
        if status == MS.LoadingMedia:
            self._set_status("loading...")
        elif status == MS.StalledMedia:
            self._set_status("buffering...")
            QTimer.singleShot(8000, self._check_stall)
        elif status in (MS.BufferedMedia, MS.LoadedMedia):
            self._set_status("live")
            self._retry_count = 0
        elif status == MS.InvalidMedia:
            self._set_status("invalid")
            self._try_retry()
        elif status in (MS.NoMedia, MS.EndOfMedia):
            self._set_status("")

    def _on_buffer(self, progress: float):
        if progress < 1.0:
            self._set_status(f"buf {int(progress * 100)}%")
        else:
            self._set_status("live")

    def _on_error(self, error, _string):
        if error != QMediaPlayer.Error.NoError:
            self._set_status("error")
            self._try_retry()

    def _check_stall(self):
        if self._engine.player.mediaStatus() == QMediaPlayer.MediaStatus.StalledMedia:
            self._try_retry()

    def _try_retry(self):
        if self._current_url is None or self._retry_count >= self._max_retries:
            if self._retry_count >= self._max_retries:
                self._set_status("failed")
            return
        
        self._retry_count += 1
        self._set_status(f"retry {self._retry_count}...")
        self._engine.player.stop()
        QTimer.singleShot(2000 * self._retry_count, self._do_retry)

    def _do_retry(self):
        url = self._resolved_url or self._current_url
        if url:
            self._engine.play_url(url)

    def _set_status(self, text: str):
        self._lbl_status.setText(text)

    def _toggle_mute(self):
        self._engine.toggle_mute()
        self._btn_mute.setText("🔇" if self._engine.is_muted() else "🔊")

    def stop(self):
        self._current_url = None
        self._resolved_url = None
        self._engine.stop()
        self._set_status("")

    def toggle_fullscreen(self):
        if self._current_url is None:
            return

        if self._fs_win is not None:
            self._exit_fullscreen()
            return

        self._video.setParent(None)
        self._engine.player.setVideoOutput(self._video)

        self._fs_win = _FullscreenOverlay(self._video, self._current_label)
        self._fs_win.closed.connect(self._exit_fullscreen)
        self._fs_win.show()

    def _exit_fullscreen(self):
        if self._fs_win is None:
            return

        self._fs_win.hide()
        self._fs_win.layout().removeWidget(self._video)

        self._video.setParent(self)
        self._video_root_layout.insertWidget(0, self._video, 1)
        self._engine.player.setVideoOutput(self._video)

        self._fs_win.deleteLater()
        self._fs_win = None

    def keyPressEvent(self, event):
        k = event.key()
        
        if k == Qt.Key_M:
            self._toggle_mute()
        elif k == Qt.Key_F11:
            self.toggle_fullscreen()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event):
        self._engine.stop()
        super().closeEvent(event)
# polytv/media_engine.py
from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer





class MediaEngine(QObject):
    playback_state_changed = Signal(QMediaPlayer.PlaybackState)
    media_status_changed = Signal(QMediaPlayer.MediaStatus)
    error_occurred = Signal(QMediaPlayer.Error, str)

    _instance = None

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self, parent=None):
        super().__init__(parent)
        self._audio = QAudioOutput()
        self._audio.setVolume(0.8)

        self._player = QMediaPlayer()
        self._player.setAudioOutput(self._audio)
        self._player.playbackStateChanged.connect(self.playback_state_changed)
        self._player.mediaStatusChanged.connect(self.media_status_changed)
        self._player.errorOccurred.connect(self.error_occurred)

    @property
    def player(self):
        return self._player

    @property
    def audio(self):
        return self._audio

    def play_url(self, url: str):
        self._player.stop()
        self._player.setSource(QUrl(url))
        self._player.play()

    def stop(self):
        self._player.stop()
        self._player.setSource(QUrl())

    def set_volume(self, v: int):
        self._audio.setVolume(v / 100.0)

    def toggle_mute(self):
        self._audio.setMuted(not self._audio.isMuted())

    def is_muted(self):
        return self._audio.isMuted()

    def volume(self):
        return int(self._audio.volume() * 100)
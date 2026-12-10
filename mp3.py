import sys
import random
from os.path import basename
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QProgressBar, QSlider, QLabel,
                             QToolButton, QListWidget, QFileDialog, QMessageBox,
                             QStatusBar)
from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput


class MusicPlayer(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("MP3 Плеер")
        self.setGeometry(100, 100, 450, 500)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # --- Прогресс-бар ---
        self.sliderProgress = QProgressBar()
        self.sliderProgress.setValue(0)
        self.sliderProgress.setMaximum(100)
        main_layout.addWidget(self.sliderProgress)

        # --- Слайдер позиции трека ---
        self.slider_track = QSlider(Qt.Orientation.Horizontal)
        self.slider_track.setMaximum(100)
        self.slider_track.setValue(0)
        main_layout.addWidget(self.slider_track)

        # --- Название трека ---
        self.label_2 = QLabel("Добавьте MP3 файлы кнопкой +")
        self.label_2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.label_2)

        # --- Кнопки управления ---
        buttons_layout = QHBoxLayout()

        self.btnShuffle = QToolButton()
        self.btnShuffle.setText("🔀")
        self.btnShuffle.setCheckable(True)
        self.btnShuffle.setToolTip("Перемешать")
        self.btnShuffle.setMinimumSize(51, 41)
        buttons_layout.addWidget(self.btnShuffle)

        self.bthPrev = QToolButton()
        self.bthPrev.setText("⏮️")
        self.bthPrev.setToolTip("Предыдущий")
        self.bthPrev.setMinimumSize(51, 41)
        buttons_layout.addWidget(self.bthPrev)

        self.bthPause = QToolButton()
        self.bthPause.setText("⏸️")
        self.bthPause.setCheckable(True)
        self.bthPause.setToolTip("Пауза")
        self.bthPause.setMinimumSize(51, 41)
        buttons_layout.addWidget(self.bthPause)

        self.bthPlay = QToolButton()
        self.bthPlay.setText("▶️")
        self.bthPlay.setCheckable(True)
        self.bthPlay.setToolTip("Играть")
        self.bthPlay.setMinimumSize(51, 41)
        buttons_layout.addWidget(self.bthPlay)

        self.bthNext = QToolButton()
        self.bthNext.setText("⏭️")
        self.bthNext.setToolTip("Следующий")
        self.bthNext.setMinimumSize(51, 41)
        buttons_layout.addWidget(self.bthNext)

        self.bthRestart = QToolButton()
        self.bthRestart.setText("🔁")
        self.bthRestart.setCheckable(True)
        self.bthRestart.setToolTip("Повтор")
        self.bthRestart.setMinimumSize(51, 41)
        buttons_layout.addWidget(self.bthRestart)

        self.bthLoop = QToolButton()
        self.bthLoop.setText("+")
        self.bthLoop.setToolTip("Добавить файлы")
        self.bthLoop.setMinimumSize(51, 41)
        buttons_layout.addWidget(self.bthLoop)

        main_layout.addLayout(buttons_layout)

        # --- Метка громкости ---
        self.labelVolume = QLabel("Громкость: 50%")
        main_layout.addWidget(self.labelVolume)

        # --- Слайдер громкости ---
        self.sliderVolume = QSlider(Qt.Orientation.Horizontal)
        self.sliderVolume.setMaximum(100)
        self.sliderVolume.setValue(50)
        main_layout.addWidget(self.sliderVolume)

        # --- Список треков ---
        self.listWidget = QListWidget()
        main_layout.addWidget(self.listWidget)

        # --- Статусная строка ---
        self.setStatusBar(QStatusBar())

        # --- Медиа-плеер и аудио-выход (PyQt6) ---
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()          # ← НОВОЕ
        self.audio_output.setVolume(0.5)            # ← громкость 0.0–1.0
        self.player.setAudioOutput(self.audio_output)  # ← подключаем к плееру

        # Состояние
        self.track_files = []
        self.current_index = -1
        self.is_shuffle = False
        self.is_loop = False

        # Таймер
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_progress)
        self.timer.start(500)

        # Привязка кнопок
        self.bthPlay.clicked.connect(self.play_track)
        self.bthPause.clicked.connect(self.pause_track)
        self.bthPrev.clicked.connect(self.prev_track)
        self.bthNext.clicked.connect(self.next_track)
        self.btnShuffle.clicked.connect(self.toggle_shuffle)
        self.bthRestart.clicked.connect(self.toggle_loop)
        self.bthLoop.clicked.connect(self.add_tracks)

        self.slider_track.valueChanged.connect(self.seek_track)
        self.sliderVolume.valueChanged.connect(self.change_volume)
        self.listWidget.itemDoubleClicked.connect(self.play_from_list)

        self.player.positionChanged.connect(self.on_position_changed)
        self.player.durationChanged.connect(self.on_duration_changed)

    # =========================================================
    #  МЕТОДЫ
    # =========================================================

    def load_track(self, index):
        if 0 <= index < len(self.track_files):
            self.current_index = index
            url = QUrl.fromLocalFile(self.track_files[index])
            self.player.setSource(url)
            self.player.setPosition(0)
            name = basename(self.track_files[index])
            self.label_2.setText(f"Сейчас играет: {name}")
            self.listWidget.setCurrentRow(index)

    def add_tracks(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Выберите MP3 файлы", "", "MP3 файлы (*.mp3)"
        )
        if not files:
            return
        for f in files:
            self.track_files.append(f)
            self.listWidget.addItem(basename(f))
        self.statusBar().showMessage(f"Добавлено файлов: {len(files)}")
        if self.current_index == -1:
            self.load_track(0)

    def play_track(self):
        if len(self.track_files) == 0:
            QMessageBox.information(self, "Пусто", "Сначала добавьте MP3 файлы кнопкой +")
            return
        if self.current_index == -1:
            self.load_track(0)
        self.player.play()
        self.bthPlay.setChecked(True)
        self.bthPause.setChecked(False)

    def pause_track(self):
        self.player.pause()
        self.bthPause.setChecked(True)
        self.bthPlay.setChecked(False)

    def next_track(self):
        if len(self.track_files) == 0:
            return
        if self.is_shuffle:
            idx = random.randint(0, len(self.track_files) - 1)
        else:
            idx = (self.current_index + 1) % len(self.track_files)
        self.load_track(idx)
        self.player.play()

    def prev_track(self):
        if len(self.track_files) == 0:
            return
        idx = (self.current_index - 1) % len(self.track_files)
        self.load_track(idx)
        self.player.play()

    def toggle_shuffle(self):
        self.is_shuffle = not self.is_shuffle
        self.btnShuffle.setChecked(self.is_shuffle)
        status = "включена" if self.is_shuffle else "выключена"
        self.statusBar().showMessage(f"Перемешка {status}")

    def toggle_loop(self):
        self.is_loop = not self.is_loop
        self.bthRestart.setChecked(self.is_loop)
        status = "включен" if self.is_loop else "выключен"
        self.statusBar().showMessage(f"Повтор {status}")

    def play_from_list(self, item):
        row = self.listWidget.row(item)
        if 0 <= row < len(self.track_files):
            self.load_track(row)
            self.player.play()

    def change_volume(self, value):
        """Изменить громкость — через QAudioOutput (PyQt6)"""
        self.audio_output.setVolume(value / 100.0)  # ← ИСПРАВЛЕНО
        self.labelVolume.setText(f"Громкость: {value}%")

    def on_position_changed(self, position):
        duration = self.player.duration()
        if duration > 0:
            percent = int(position * 100 / duration)
            self.slider_track.blockSignals(True)
            self.slider_track.setValue(percent)
            self.slider_track.blockSignals(False)
            self.sliderProgress.blockSignals(True)
            self.sliderProgress.setValue(percent)
            self.sliderProgress.blockSignals(False)

    def on_duration_changed(self, duration):
        self.slider_track.setMaximum(100)
        self.sliderProgress.setMaximum(100)

    def seek_track(self, value):
        duration = self.player.duration()
        if duration > 0:
            new_pos = int(duration * value / 100)
            self.player.setPosition(new_pos)

    def update_progress(self):
        duration = self.player.duration()
        position = self.player.position()
        if duration > 0:
            percent = int(position * 100 / duration)
            self.sliderProgress.setValue(percent)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MusicPlayer()
    window.show()
    sys.exit(app.exec())
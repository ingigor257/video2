# video_uniquifier_gui_pyqt.py - PyQt6 GUI с CSS поддержкой
import sys
import json
import os
import threading
import queue
import random
import shutil
import math
import subprocess
import instaloader
import re
import telebot
from pathlib import Path
from datetime import datetime
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QSlider, QComboBox,
    QCheckBox, QFileDialog, QMessageBox, QScrollArea, QFrame,
    QStackedWidget, QSpinBox, QDoubleSpinBox, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve, QVariantAnimation, QEvent
from PyQt6.QtGui import QFont, QPalette, QColor

# === DEFAULT CONFIG ===
DEFAULT_CONFIG = {
    'input_folder': 'input',
    'output_folder': 'output',
    'music_folder': 'music',
    'instagram_username': '',
    'instagram_password': '',
    'telegram_token': '',
    'add_music': True,
    'copies_per_video': 5,
    'angle_zoom_map': {
        '-3': 1.085, '-2': 1.05, '-1': 1.025,
        '1': 1.025, '2': 1.05, '3': 1.085
    },
    'video_settings': {
        'output_resolution': '1080x1920',
        'video_codec': 'libx264',
        'video_preset': 'veryfast',
        'video_crf': 23,
        'audio_codec': 'aac',
        'audio_bitrate': '128k',
        'pixel_format': 'yuv420p'
    },
    'effects_settings': {
        'mirror_probability': 0.5,
        'color_balance_probability': 0.7,
        'brightness_contrast_probability': 0.5,
        'saturation_probability': 0.5,
        'color_balance_range': 0.05,
        'brightness_range': 0.02,
        'contrast_min': 0.98,
        'contrast_max': 1.02,
        'saturation_min': 0.95,
        'saturation_max': 1.05
    }
}

# === CSS STYLES ===
MAIN_STYLESHEET = """
QMainWindow {
    background-color: #0a0e1a;
}

QWidget {
    background-color: #0a0e1a;
    color: #e8eaf0;
    font-family: 'Segoe UI', 'Inter', Arial, sans-serif;
}

/* Base Button Style - без обводки при наведении */
QPushButton {
    background-color: #252b3d;
    color: #e8eaf0;
    border: 2px solid #2a3142;
    border-radius: 12px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: bold;
    min-height: 40px;
    outline: none;
}

QPushButton:hover {
    background-color: #2d3548;
    border-color: #353c52;
}

QPushButton:pressed {
    background-color: #1e2433;
}

QPushButton:disabled {
    background-color: #1e2433;
    color: #5a6275;
    border-color: #2a3142;
}

QPushButton:focus {
    outline: none;
    border: 2px solid #2a3142;
}

/* Primary Action Buttons */
.btn-primary {
    background-color: #00994d;
    border: 2px solid #007a3d;
}

.btn-primary:hover {
    background-color: #00b35c;
    border: 2px solid #00994d;
}

/* Danger Buttons */
.btn-danger {
    background-color: #cc0033;
    border: 2px solid #990026;
}

.btn-danger:hover {
    background-color: #e6003d;
    border: 2px solid #cc0033;
}

/* Glass Card Style */
.glass-card {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #1e2433, stop:1 #1a1f2e);
    border: 1px solid #2a3142;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

/* Settings Input Frame */
.settings-input-frame {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #252b3d, stop:1 #1e2433);
    border: none;
    border-radius: 10px;
    padding: 15px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
}

.settings-input-frame:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #2d3548, stop:1 #252b3d);
}

/* Sidebar */
.sidebar {
    background-color: #151a27;
    border-right: 1px solid #2a3142;
}

/* Text Inputs */
QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox {
    background-color: #1a1f2e;
    color: #e8eaf0;
    border: 2px solid #2a3142;
    border-radius: 10px;
    padding: 10px 15px;
    font-size: 13px;
    selection-background-color: #00ccff;
}

QLineEdit:hover, QTextEdit:hover {
    border-color: #353c52;
    background-color: #1e2433;
}

QLineEdit:focus, QTextEdit:focus {
    border: 2px solid #00ccff;
    background-color: #252b3d;
}

/* ComboBox */
QComboBox {
    background-color: #1a1f2e;
    color: #e8eaf0;
    border: 2px solid #2a3142;
    border-radius: 10px;
    padding: 10px 15px;
    font-size: 13px;
    min-height: 20px;
}

QComboBox:hover {
    border-color: #353c52;
    background-color: #1e2433;
}

QComboBox:focus {
    border: 2px solid #00ccff;
    background-color: #252b3d;
}

QComboBox::drop-down {
    border: none;
    width: 35px;
    subcontrol-position: right;
    background-color: transparent;
}

QComboBox::down-arrow {
    image: none;
    border: none;
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #e8eaf0;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #1e2433;
    color: #e8eaf0;
    selection-background-color: #00ccff;
    selection-color: #ffffff;
    border: 2px solid #2a3142;
    border-radius: 10px;
    padding: 5px;
    outline: none;
}

QComboBox QAbstractItemView::item {
    min-height: 35px;
    padding: 5px 10px;
    border-radius: 6px;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #2a3142;
}

QComboBox QAbstractItemView::item:selected {
    background-color: #00ccff;
    color: #ffffff;
}

/* Sliders */
QSlider {
    background: transparent;
}

QSlider::groove:horizontal {
    height: 10px;
    background: #1a1f2e;
    border: none;
    border-radius: 5px;
}

QSlider::handle:horizontal {
    width: 20px;
    height: 20px;
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                                fx:0.5, fy:0.5,
                                stop:0 #00ffff, stop:1 #00ccff);
    border: none;
    border-radius: 10px;
    margin: -5px 0;
}

QSlider::handle:horizontal:hover {
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                                fx:0.5, fy:0.5,
                                stop:0 #33ffff, stop:1 #00ddff);
    width: 20px;
    height: 20px;
    border-radius: 10px;
    margin: -5px 0;
}

QSlider::add-page:horizontal {
    background: #1a1f2e;
    border: none;
    border-radius: 5px;
}

QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #00ccff, stop:0.5 #00ffcc, stop:1 #b026ff);
    border: none;
    border-radius: 5px;
}

/* CheckBox */
QCheckBox {
    spacing: 10px;
    color: #e8eaf0;
    font-size: 13px;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #2a3142;
    border-radius: 4px;
    background-color: #1a1f2e;
}

QCheckBox::indicator:hover {
    background-color: #252b3d;
}

QCheckBox::indicator:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #00ffff, stop:1 #00ccff);
    border: 2px solid #00ccff;
}

QCheckBox::indicator:checked:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #33ffff, stop:1 #00ddff);
}

/* ScrollBar */
QScrollBar:vertical {
    background: transparent;
    width: 12px;
    border: none;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background: #2a3142;
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #00ccff;
}

QScrollBar::add-line:vertical {
    height: 0px;
}

QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: transparent;
}

/* Labels */
QLabel {
    color: #e8eaf0;
    background: transparent;
}

.label-title {
    font-size: 32px;
    font-weight: bold;
    color: #00ffff;
}

.label-section {
    font-size: 18px;
    font-weight: bold;
    color: #e8eaf0;
}

.label-secondary {
    color: #8b92a8;
    font-size: 13px;
}

.label-muted {
    color: #5a6275;
    font-size: 11px;
}

/* Status Indicators */
.status-ready {
    color: #00ccff;
}

.status-working {
    color: #ffaa00;
}

.status-error {
    color: #ff0055;
}

.status-success {
    color: #00cc66;
}

/* Progress Bar */
QProgressBar {
    background-color: #252b3d;
    border: 1px solid #2a3142;
    border-radius: 8px;
    text-align: center;
    color: #e8eaf0;
    height: 25px;
}

QProgressBar::chunk {
    background-color: #00ffff;
    border-radius: 7px;
}
"""

class SimpleButton(QPushButton):
    """Простая кнопка без эффектов свечения, только лёгкая анимация при наведении"""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        # Просто кнопка, CSS стили применяются автоматически

class GlowButton(QPushButton):
    """Кнопка с анимированным размытым свечением волной (только для навигации)"""
    def __init__(self, text, parent=None, glow=True):
        super().__init__(text, parent)
        self.glow_enabled = glow

        # Создаём градиент из цветов как в CSS примере
        self.gradient_colors = [
            QColor('#ff0000'),  # Red
            QColor('#ff7300'),  # Orange
            QColor('#fffb00'),  # Yellow
            QColor('#48ff00'),  # Green
            QColor('#00ffd5'),  # Cyan
            QColor('#002bff'),  # Blue
            QColor('#7a00ff'),  # Purple
            QColor('#ff00c8'),  # Pink
            QColor('#ff0000'),  # Red (повтор для зацикливания)
        ]

        # Позиция градиента для анимации (0.0 - 4.0 соответствует background-size: 400%)
        self.gradient_position = 0.0
        self.glow_opacity = 0.0  # Прозрачность свечения (0-1)

        # Эффект тени для свечения
        from PyQt6.QtWidgets import QGraphicsDropShadowEffect
        self.shadow_effect = QGraphicsDropShadowEffect(self)
        self.shadow_effect.setBlurRadius(30)  # Большое размытие для яркого эффекта
        self.shadow_effect.setOffset(0, 0)  # Центрированное свечение
        self.shadow_effect.setColor(QColor(255, 0, 0, 0))  # Начальный цвет (прозрачный)
        self.setGraphicsEffect(self.shadow_effect)

        if self.glow_enabled:
            # Таймер для анимации движения градиента (как animation: animate 20s linear infinite)
            self.gradient_timer = QTimer(self)
            self.gradient_timer.timeout.connect(self._animate_gradient)
            self.gradient_timer.setInterval(50)  # 50ms = плавная анимация

            # Анимация прозрачности (fade in/out) как transition: opacity .3s
            self.fade_animation = QVariantAnimation(self)
            self.fade_animation.setDuration(300)  # 300ms как в CSS
            self.fade_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
            self.fade_animation.valueChanged.connect(self._update_glow_opacity)

    def enterEvent(self, event):
        """Запуск анимации при наведении"""
        if self.glow_enabled and self.isEnabled():
            # Fade in - плавное появление как в CSS (opacity .3s)
            self.fade_animation.setStartValue(0.0)
            self.fade_animation.setEndValue(1.0)
            self.fade_animation.start()
            # Запускаем анимацию градиента
            self.gradient_timer.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Остановка анимации при уходе курсора"""
        if self.glow_enabled:
            # Fade out - плавное исчезновение
            self.fade_animation.setStartValue(self.glow_opacity)
            self.fade_animation.setEndValue(0.0)
            self.fade_animation.start()
            # Останавливаем анимацию градиента
            self.gradient_timer.stop()
        super().leaveEvent(event)

    def _update_glow_opacity(self, value):
        """Обновление прозрачности свечения"""
        self.glow_opacity = value
        # Обновляем текущий цвет градиента с новой прозрачностью
        self._update_gradient_color()

    def _get_gradient_color_at_position(self, position):
        """Получить цвет из градиента на определённой позиции (0.0 - 4.0)"""
        # Нормализуем позицию к диапазону цветов
        num_colors = len(self.gradient_colors) - 1  # -1 потому что последний = первому

        # Вычисляем позицию в массиве цветов
        color_position = (position * num_colors / 4.0) % num_colors

        # Получаем индексы соседних цветов
        color_index = int(color_position)
        next_index = (color_index + 1) % len(self.gradient_colors)

        # Интерполируем между двумя цветами
        t = color_position - color_index
        color1 = self.gradient_colors[color_index]
        color2 = self.gradient_colors[next_index]

        r = int(color1.red() + (color2.red() - color1.red()) * t)
        g = int(color1.green() + (color2.green() - color1.green()) * t)
        b = int(color1.blue() + (color2.blue() - color1.blue()) * t)

        return QColor(r, g, b)

    def _update_gradient_color(self):
        """Обновить цвет свечения на основе текущей позиции градиента"""
        color = self._get_gradient_color_at_position(self.gradient_position)
        alpha = int(255 * self.glow_opacity)
        glow_color = QColor(color.red(), color.green(), color.blue(), alpha)
        self.shadow_effect.setColor(glow_color)

    def _animate_gradient(self):
        """Анимация движения градиента (как в CSS @keyframes animate)"""
        # Движение градиента: 0% -> 50% (0 -> 400%) -> 100% (обратно к 0)
        # 20 секунд в CSS = 20000ms, с интервалом 50ms получаем 400 шагов
        # Скорость: 4.0 / 400 = 0.01 за шаг
        speed = 0.01

        self.gradient_position += speed

        # Зациклить позицию (0.0 - 4.0)
        if self.gradient_position >= 4.0:
            self.gradient_position = 0.0

        # Обновить цвет на основе новой позиции
        self._update_gradient_color()


class VideoUniquifierApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("◈ VIDEO UNIQUIFIER PRO ◈")
        self.setGeometry(100, 100, 1700, 950)

        # Load configuration
        self.config_file = Path("video_uniquifier_config.json")
        self.config = self.load_config()

        # Processing state
        self.is_running = False
        self.is_downloading = False
        self.stop_requested = False
        self.processed_count = 0
        self.failed_count = 0
        self.total_count = 0

        # Telegram bot
        self.bot = None
        self.bot_thread = None
        self.user_states = {}

        # List of sliders to disable wheel
        self.sliders = []

        # Apply stylesheet
        self.setStyleSheet(MAIN_STYLESHEET)

        # Setup UI
        self.setup_ui()

        # Install event filter on sliders
        for slider in self.sliders:
            slider.installEventFilter(self)

        # Auto-start Telegram bot
        if self.config.get('telegram_token'):
            self.start_telegram_bot()

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Wheel and isinstance(obj, QSlider):
            return True  # Ignore wheel events on sliders
        return super().eventFilter(obj, event)

    def load_config(self):
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    config = DEFAULT_CONFIG.copy()
                    config.update(loaded)
                    return config
            except:
                pass
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

    def setup_ui(self):
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Sidebar
        self.create_sidebar(main_layout)

        # Content area (stacked widget for different sections)
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack, 1)

        # Create sections
        self.create_dashboard_section()
        self.create_settings_section()
        self.create_console_section()

        # Show dashboard by default
        self.show_section(0)

    def create_sidebar(self, parent_layout):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setProperty("class", "sidebar")
        sidebar.setFixedWidth(280)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 30, 20, 20)
        sidebar_layout.setSpacing(20)

        # Title in glass card
        title_frame = QFrame()
        title_frame.setProperty("class", "glass-card")
        title_layout = QVBoxLayout(title_frame)
        title_layout.setContentsMargins(10, 10, 10, 10)

        title = QLabel("◈ VIDEO\nUNIQUIFIER")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #00ffff;")
        title_layout.addWidget(title)
        sidebar_layout.addWidget(title_frame)

        # Status indicator
        status_frame = QFrame()
        status_frame.setProperty("class", "glass-card")
        status_layout = QHBoxLayout(status_frame)
        self.status_label = QLabel("● ГОТОВА")
        self.status_label.setProperty("class", "status-ready")
        self.status_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        status_layout.addWidget(self.status_label, alignment=Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(status_frame)

        sidebar_layout.addSpacing(20)

        # Navigation buttons
        nav_items = [
            ("📊 Dashboard", 0),
            ("⚙️ Настройки", 1),
            ("📝 Консоль", 2),
        ]

        self.nav_buttons = []
        for text, index in nav_items:
            btn = GlowButton(text, glow=True)  # Навигационные кнопки с blur glow
            btn.setMinimumHeight(50)
            btn.clicked.connect(lambda checked, idx=index: self.show_section(idx))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sidebar_layout.addSpacing(20)

        # Statistics
        stats_frame = QFrame()
        stats_frame.setProperty("class", "glass-card")
        stats_layout = QVBoxLayout(stats_frame)

        stats_title = QLabel("◈ СТАТИСТИКА")
        stats_title.setProperty("class", "label-secondary")
        stats_layout.addWidget(stats_title)

        self.stat_labels = {}
        stats_data = [
            ("Обработано", "processed", "#00cc66"),
            ("Ошибок", "failed", "#ff0055"),
            ("Всего", "total", "#00ccff"),
        ]

        for label_text, key, color in stats_data:
            stat_row = QHBoxLayout()
            label = QLabel(label_text)
            label.setProperty("class", "label-muted")
            value = QLabel("0")
            value.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 14px;")
            stat_row.addWidget(label)
            stat_row.addStretch()
            stat_row.addWidget(value)
            stats_layout.addLayout(stat_row)
            self.stat_labels[key] = value

        sidebar_layout.addWidget(stats_frame)
        sidebar_layout.addStretch()

        parent_layout.addWidget(sidebar)

    def create_dashboard_section(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        dashboard = QWidget()
        layout = QVBoxLayout(dashboard)
        layout.setSpacing(20)

        # Header
        header = QLabel("◈ ПАНЕЛЬ УПРАВЛЕНИЯ")
        header.setProperty("class", "label-title")
        layout.addWidget(header)

        # Statistics cards
        stats_row = QHBoxLayout()
        self.dashboard_stats = {}

        stat_cards = [
            ("Входных видео", "input", "#00ffff"),
            ("Музыкальных треков", "music", "#b026ff"),
            ("Будет создано", "output", "#00ccff"),
        ]

        for label_text, key, color in stat_cards:
            card = self.create_stat_card(label_text, "0", color)
            stats_row.addWidget(card)
            self.dashboard_stats[key] = card.findChild(QLabel, "value")

        layout.addLayout(stats_row)

        # Download section
        download_card = QFrame()
        download_card.setProperty("class", "glass-card")
        download_layout = QVBoxLayout(download_card)

        download_title = QLabel("◈ ЗАГРУЗКА REELS ИЗ INSTAGRAM")
        download_title.setProperty("class", "label-section")
        download_layout.addWidget(download_title)

        info = QLabel("Вставьте URL Reels или @username (по одному на строку)")
        info.setProperty("class", "label-muted")
        download_layout.addWidget(info)

        self.reels_text = QTextEdit()
        self.reels_text.setMaximumHeight(150)
        download_layout.addWidget(self.reels_text)

        buttons_row = QHBoxLayout()
        self.download_btn = SimpleButton("⬇️ ЗАГРУЗИТЬ")
        self.download_btn.setProperty("class", "btn-primary")
        self.download_btn.setStyleSheet("background-color: #00994d;")
        self.download_btn.setMinimumHeight(50)
        self.download_btn.clicked.connect(lambda: self.start_download(False))
        buttons_row.addWidget(self.download_btn)

        self.download_process_btn = SimpleButton("⬇️ ЗАГРУЗИТЬ И ОБРАБОТАТЬ")
        self.download_process_btn.setProperty("class", "btn-primary")
        self.download_process_btn.setStyleSheet("background-color: #00994d;")
        self.download_process_btn.setMinimumHeight(50)
        self.download_process_btn.clicked.connect(lambda: self.start_download(True))
        buttons_row.addWidget(self.download_process_btn)

        download_layout.addLayout(buttons_row)
        layout.addWidget(download_card)

        # Control section
        control_card = QFrame()
        control_card.setProperty("class", "glass-card")
        control_layout = QVBoxLayout(control_card)

        control_title = QLabel("◈ УПРАВЛЕНИЕ ОБРАБОТКОЙ")
        control_title.setProperty("class", "label-section")
        control_layout.addWidget(control_title)

        control_buttons = QHBoxLayout()
        self.start_btn = SimpleButton("▶ ЗАПУСТИТЬ ОБРАБОТКУ")
        self.start_btn.setProperty("class", "btn-primary")
        self.start_btn.setStyleSheet("background-color: #00994d; font-size: 16px;")
        self.start_btn.setMinimumHeight(60)
        self.start_btn.setMinimumWidth(300)
        self.start_btn.clicked.connect(self.start_processing)
        control_buttons.addWidget(self.start_btn)

        self.stop_btn = SimpleButton("⏹ ОСТАНОВИТЬ")
        self.stop_btn.setProperty("class", "btn-danger")
        self.stop_btn.setStyleSheet("background-color: #cc0033; font-size: 16px;")
        self.stop_btn.setMinimumHeight(60)
        self.stop_btn.setMinimumWidth(200)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_processing)
        control_buttons.addWidget(self.stop_btn)

        control_layout.addLayout(control_buttons)

        self.current_video_label = QLabel("")
        self.current_video_label.setProperty("class", "label-secondary")
        self.current_video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        control_layout.addWidget(self.current_video_label)

        layout.addWidget(control_card)
        layout.addStretch()

        scroll.setWidget(dashboard)
        self.content_stack.addWidget(scroll)

    def create_stat_card(self, title, value, color):
        card = QFrame()
        card.setProperty("class", "glass-card")
        card_layout = QVBoxLayout(card)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel(title)
        title_label.setProperty("class", "label-secondary")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title_label)

        value_label = QLabel(value)
        value_label.setObjectName("value")
        value_label.setStyleSheet(f"color: {color}; font-size: 40px; font-weight: bold;")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(value_label)

        return card

    def create_settings_section(self):
        """Создание полного раздела настроек"""
        settings_widget = QWidget()
        main_layout = QVBoxLayout(settings_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Scroll area for settings
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        settings_content = QWidget()
        layout = QVBoxLayout(settings_content)
        layout.setSpacing(20)

        # Header
        header = QLabel("◈ НАСТРОЙКИ")
        header.setProperty("class", "label-title")
        layout.addWidget(header)

        # === FOLDERS ===
        folders_card = QFrame()
        folders_card.setProperty("class", "glass-card")
        folders_layout = QVBoxLayout(folders_card)

        folders_title = QLabel("◈ ПАПКИ")
        folders_title.setProperty("class", "label-section")
        folders_layout.addWidget(folders_title)

        self.create_folder_input(folders_layout, "Папка с входными видео", "input_folder")
        self.create_folder_input(folders_layout, "Папка для выходных видео", "output_folder")
        self.create_folder_input(folders_layout, "Папка с музыкой", "music_folder")

        layout.addWidget(folders_card)

        # === INSTAGRAM ===
        instagram_card = QFrame()
        instagram_card.setProperty("class", "glass-card")
        instagram_layout = QVBoxLayout(instagram_card)

        instagram_title = QLabel("◈ INSTAGRAM")
        instagram_title.setProperty("class", "label-section")
        instagram_layout.addWidget(instagram_title)

        self.create_text_input(instagram_layout, "Instagram Username", "instagram_username")
        self.create_text_input(instagram_layout, "Instagram Password", "instagram_password", password=True)

        layout.addWidget(instagram_card)

        # === TELEGRAM ===
        telegram_card = QFrame()
        telegram_card.setProperty("class", "glass-card")
        telegram_layout = QVBoxLayout(telegram_card)

        telegram_title = QLabel("◈ TELEGRAM BOT")
        telegram_title.setProperty("class", "label-section")
        telegram_layout.addWidget(telegram_title)

        self.create_text_input(telegram_layout, "Telegram Bot Token", "telegram_token")

        telegram_info = QLabel("Telegram бот запускается автоматически при запуске приложения")
        telegram_info.setProperty("class", "label-muted")
        telegram_info.setWordWrap(True)
        telegram_layout.addWidget(telegram_info)

        layout.addWidget(telegram_card)

        # === ANGLE-ZOOM MAPPING ===
        angles_card = QFrame()
        angles_card.setProperty("class", "glass-card")
        angles_layout = QVBoxLayout(angles_card)

        angles_title = QLabel("◈ УГЛЫ И ЗУМЫ (Angle-to-Zoom Mapping)")
        angles_title.setProperty("class", "label-section")
        angles_layout.addWidget(angles_title)

        self.angle_entries = {}
        for angle in [-15, -10, -5, 0, 5, 10, 15]:
            self.create_angle_zoom_input(angles_layout, angle)

        layout.addWidget(angles_card)

        # === COPIES ===
        copies_card = QFrame()
        copies_card.setProperty("class", "glass-card")
        copies_layout = QVBoxLayout(copies_card)

        copies_title = QLabel("◈ КОЛИЧЕСТВО КОПИЙ")
        copies_title.setProperty("class", "label-section")
        copies_layout.addWidget(copies_title)

        self.create_slider_input(copies_layout, "Количество копий на видео", "copies_per_video", 1, 20)

        # Add music switch in a proper frame
        self.create_checkbox_input(copies_layout, "Добавлять музыку к видео", "add_music",
                                   "Если выключено, оригинальный звук видео будет сохранён")

        layout.addWidget(copies_card)

        # === VIDEO SETTINGS ===
        video_card = QFrame()
        video_card.setProperty("class", "glass-card")
        video_layout = QVBoxLayout(video_card)

        video_title = QLabel("◈ НАСТРОЙКИ ВИДЕО")
        video_title.setProperty("class", "label-section")
        video_layout.addWidget(video_title)

        self.create_dropdown_input(video_layout, "Разрешение выхода", "output_resolution",
                                   ["1920x1080", "1280x720", "720x1280", "1080x1920"])
        self.create_dropdown_input(video_layout, "Видеокодек", "video_codec",
                                   ["libx264", "libx265", "libvpx-vp9"])
        self.create_dropdown_input(video_layout, "Preset", "video_preset",
                                   ["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"])
        self.create_slider_input(video_layout, "CRF (качество)", "video_crf", 0, 51)
        self.create_dropdown_input(video_layout, "Аудиокодек", "audio_codec",
                                   ["aac", "libmp3lame", "libopus"])
        self.create_dropdown_input(video_layout, "Битрейт аудио", "audio_bitrate",
                                   ["128k", "192k", "256k", "320k"])
        self.create_dropdown_input(video_layout, "Pixel Format", "pixel_format",
                                   ["yuv420p", "yuv444p", "rgb24"])

        layout.addWidget(video_card)

        # === EFFECTS SETTINGS ===
        effects_card = QFrame()
        effects_card.setProperty("class", "glass-card")
        effects_layout = QVBoxLayout(effects_card)

        effects_title = QLabel("◈ НАСТРОЙКИ ЭФФЕКТОВ")
        effects_title.setProperty("class", "label-section")
        effects_layout.addWidget(effects_title)

        self.create_slider_input(effects_layout, "Вероятность зеркала", "mirror_probability", 0, 1, step=0.1)
        self.create_slider_input(effects_layout, "Вероятность цветокоррекции", "color_balance_probability", 0, 1, step=0.1)
        self.create_slider_input(effects_layout, "Вероятность яркость/контраст", "brightness_contrast_probability", 0, 1, step=0.1)
        self.create_slider_input(effects_layout, "Вероятность насыщенности", "saturation_probability", 0, 1, step=0.1)
        self.create_slider_input(effects_layout, "Диапазон цветокоррекции", "color_balance_range", 0, 0.1, step=0.01)
        self.create_slider_input(effects_layout, "Диапазон яркости", "brightness_range", 0, 0.1, step=0.01)

        # Range inputs for contrast and saturation
        self.create_range_slider_input(effects_layout, "Диапазон контраста", "contrast_min", "contrast_max")
        self.create_range_slider_input(effects_layout, "Диапазон насыщенности", "saturation_min", "saturation_max")

        layout.addWidget(effects_card)
        layout.addStretch()

        scroll.setWidget(settings_content)
        main_layout.addWidget(scroll)

        self.content_stack.addWidget(settings_widget)

    def create_console_section(self):
        console_widget = QWidget()
        layout = QVBoxLayout(console_widget)

        header = QLabel("◈ КОНСОЛЬ")
        header.setProperty("class", "label-title")
        layout.addWidget(header)

        clear_btn = QPushButton("🧹 ОЧИСТИТЬ")
        clear_btn.setMaximumWidth(150)
        clear_btn.clicked.connect(self.clear_console)
        layout.addWidget(clear_btn)

        self.console_text = QTextEdit()
        self.console_text.setReadOnly(True)
        self.console_text.setStyleSheet("font-family: 'Consolas', monospace; font-size: 12px;")
        layout.addWidget(self.console_text)

        self.content_stack.addWidget(console_widget)

    def show_section(self, index):
        self.content_stack.setCurrentIndex(index)

    def clear_console(self):
        self.console_text.clear()

    def log(self, message):
        self.console_text.append(message)

    def start_download(self, auto_process):
        self.log("Загрузка начата...")

    def start_processing(self):
        self.log("Обработка начата...")
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.status_label.setText("● РАБОТАЕТ")
        self.status_label.setProperty("class", "status-working")
        self.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #ffaa00;")

    def stop_processing(self):
        self.stop_requested = True
        self.log("Остановка запрошена...")

    def start_telegram_bot(self):
        self.log("Telegram бот запускается автоматически...")

    # === HELPER METHODS FOR SETTINGS ===

    def create_text_input(self, parent, label, config_key, password=False):
        """Создать текстовое поле ввода"""
        from PyQt6.QtWidgets import QLineEdit

        frame = QFrame()
        frame.setProperty("class", "settings-input-frame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(8)

        label_widget = QLabel(label)
        label_widget.setProperty("class", "label-secondary")
        label_widget.setStyleSheet("font-size: 13px; font-weight: bold; color: #a0a8b8;")
        layout.addWidget(label_widget)

        entry = QLineEdit()
        entry.setText(self.config.get(config_key, ''))
        entry.setPlaceholderText(f"Введите {label.lower()}...")
        if password:
            entry.setEchoMode(QLineEdit.EchoMode.Password)
        entry.textChanged.connect(self.auto_save_settings)
        layout.addWidget(entry)

        parent.addWidget(frame)
        setattr(self, f"{config_key}_entry", entry)

    def create_folder_input(self, parent, label, config_key):
        """Создать поле выбора папки"""
        from PyQt6.QtWidgets import QLineEdit, QFileDialog

        frame = QFrame()
        frame.setProperty("class", "settings-input-frame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(8)

        label_widget = QLabel(label)
        label_widget.setProperty("class", "label-secondary")
        label_widget.setStyleSheet("font-size: 13px; font-weight: bold; color: #a0a8b8;")
        layout.addWidget(label_widget)

        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)

        entry = QLineEdit()
        entry.setText(self.config.get(config_key, ''))
        entry.setPlaceholderText("Выберите папку...")
        entry.textChanged.connect(self.auto_save_settings)
        input_layout.addWidget(entry)

        browse_btn = SimpleButton("📁 Обзор")
        browse_btn.setMinimumWidth(90)
        browse_btn.setMaximumHeight(38)
        browse_btn.setStyleSheet("""
            QPushButton {
                background-color: #2a3142;
                border: 2px solid #353c52;
                border-radius: 8px;
                font-size: 12px;
                padding: 8px 12px;
            }
            QPushButton:hover {
                background-color: #353c52;
                border-color: #00ccff;
            }
        """)
        browse_btn.clicked.connect(lambda: self.browse_folder(config_key))
        input_layout.addWidget(browse_btn)

        layout.addLayout(input_layout)
        parent.addWidget(frame)
        setattr(self, f"{config_key}_entry", entry)

    def create_angle_zoom_input(self, parent, angle):
        """Создать поле для угол-зум маппинга"""
        from PyQt6.QtWidgets import QLineEdit

        frame = QFrame()
        frame.setProperty("class", "settings-input-frame")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)

        label = QLabel(f"Угол {int(angle):+d}° Zoom")
        label.setProperty("class", "label-secondary")
        label.setMinimumWidth(150)
        layout.addWidget(label)

        entry = QLineEdit()
        entry.setText(str(self.config.get('angle_zoom_map', {}).get(angle, 1.0)))
        entry.setMaximumWidth(100)
        entry.textChanged.connect(self.auto_save_settings)
        layout.addWidget(entry)
        layout.addStretch()

        parent.addWidget(frame)
        self.angle_entries[angle] = entry

    def create_slider_input(self, parent, label, config_key, min_val, max_val, step=0.1):
        """Создать слайдер"""
        from PyQt6.QtWidgets import QSlider

        frame = QFrame()
        frame.setProperty("class", "settings-input-frame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 20, 15, 20)
        layout.setSpacing(10)

        # Header with label and value
        header_layout = QHBoxLayout()
        label_widget = QLabel(label)
        label_widget.setProperty("class", "label-secondary")
        label_widget.setStyleSheet("font-size: 13px; font-weight: bold; color: #a0a8b8;")
        header_layout.addWidget(label_widget)

        # Получить значение из конфига
        if config_key in ['video_crf', 'copies_per_video']:
            value = self.config.get(config_key, (min_val + max_val) / 2)
        else:
            value = self.config.get('effects_settings', {}).get(config_key, (min_val + max_val) / 2)

        value_label = QLabel(f"{value:.2f}" if step < 1 else f"{int(value)}")
        value_label.setMinimumWidth(60)
        value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        value_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #00ffff;
            background-color: #1a1f2e;
            border: 1px solid #2a3142;
            border-radius: 6px;
            padding: 4px 10px;
        """)
        header_layout.addWidget(value_label)
        layout.addLayout(header_layout)

        # Slider
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setMinimum(int(min_val / step))
        slider.setMaximum(int(max_val / step))
        slider.setValue(int(value / step))
        slider.valueChanged.connect(self.auto_save_settings)
        layout.addWidget(slider)

        # Min/Max labels
        minmax_layout = QHBoxLayout()
        min_label = QLabel(str(min_val))
        min_label.setStyleSheet("font-size: 11px; color: #6b7280;")
        minmax_layout.addWidget(min_label)
        minmax_layout.addStretch()
        max_label = QLabel(str(max_val))
        max_label.setStyleSheet("font-size: 11px; color: #6b7280;")
        minmax_layout.addWidget(max_label)
        layout.addLayout(minmax_layout)

        def update_label(val):
            if step < 1:
                value_label.setText(f"{val * step:.2f}")
            else:
                value_label.setText(f"{int(val * step)}")

        slider.valueChanged.connect(update_label)

        parent.addWidget(frame)
        setattr(self, f"{config_key}_slider", slider)
        self.sliders.append(slider)

    def create_dropdown_input(self, parent, label, config_key, options):
        """Создать выпадающий список"""
        from PyQt6.QtWidgets import QComboBox

        frame = QFrame()
        frame.setProperty("class", "settings-input-frame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(8)

        label_widget = QLabel(label)
        label_widget.setProperty("class", "label-secondary")
        label_widget.setStyleSheet("font-size: 13px; font-weight: bold; color: #a0a8b8;")
        layout.addWidget(label_widget)

        dropdown = QComboBox()
        dropdown.addItems(options)

        current_value = self.config.get('video_settings', {}).get(config_key, options[0])
        index = options.index(current_value) if current_value in options else 0
        dropdown.setCurrentIndex(index)

        dropdown.currentIndexChanged.connect(self.auto_save_settings)
        layout.addWidget(dropdown)

        parent.addWidget(frame)
        setattr(self, f"{config_key}_dropdown", dropdown)

    def create_range_slider_input(self, parent, label, min_key, max_key):
        """Создать два поля для минимума и максимума"""
        from PyQt6.QtWidgets import QLineEdit

        frame = QFrame()
        frame.setProperty("class", "settings-input-frame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)

        label_widget = QLabel(label)
        label_widget.setProperty("class", "label-secondary")
        layout.addWidget(label_widget)

        min_layout = QHBoxLayout()
        min_label = QLabel("Min")
        min_label.setMinimumWidth(40)
        min_layout.addWidget(min_label)

        min_entry = QLineEdit()
        min_entry.setText(str(self.config.get('effects_settings', {}).get(min_key, 0.8)))
        min_entry.setMaximumWidth(100)
        min_entry.textChanged.connect(self.auto_save_settings)
        min_layout.addWidget(min_entry)
        min_layout.addStretch()
        layout.addLayout(min_layout)

        max_layout = QHBoxLayout()
        max_label = QLabel("Max")
        max_label.setMinimumWidth(40)
        max_layout.addWidget(max_label)

        max_entry = QLineEdit()
        max_entry.setText(str(self.config.get('effects_settings', {}).get(max_key, 1.2)))
        max_entry.setMaximumWidth(100)
        max_entry.textChanged.connect(self.auto_save_settings)
        max_layout.addWidget(max_entry)
        max_layout.addStretch()
        layout.addLayout(max_layout)

        parent.addWidget(frame)
        setattr(self, f"{min_key}_entry", min_entry)
        setattr(self, f"{max_key}_entry", max_entry)

    def create_checkbox_input(self, parent, label, config_key, description=""):
        """Создать чекбокс с описанием"""
        from PyQt6.QtWidgets import QCheckBox

        frame = QFrame()
        frame.setProperty("class", "settings-input-frame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Main checkbox row
        checkbox_layout = QHBoxLayout()
        checkbox_layout.setSpacing(12)

        checkbox = QCheckBox()
        checkbox.setChecked(self.config.get(config_key, True))
        checkbox.setStyleSheet("""
            QCheckBox {
                background: transparent;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 22px;
                height: 22px;
                border: 2px solid #2a3142;
                border-radius: 6px;
                background-color: #1a1f2e;
            }
            QCheckBox::indicator:hover {
                background-color: #252b3d;
                border-color: #353c52;
            }
            QCheckBox::indicator:checked {
                background-color: #00ccff;
                border: 2px solid #00ccff;
            }
            QCheckBox::indicator:checked:hover {
                background-color: #33ffff;
                border: 2px solid #00ddff;
            }
        """)

        # Add checkmark using QPainter
        from PyQt6.QtGui import QPainter, QPen, QColor
        from PyQt6.QtCore import QPoint

        original_paint = checkbox.paintEvent

        def paint_with_checkmark(event):
            original_paint(event)
            if checkbox.isChecked():
                painter = QPainter(checkbox)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                pen = QPen(QColor(255, 255, 255), 2.2)
                pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
                painter.setPen(pen)

                # Draw checkmark (centered in the box)
                # Short line (left part of checkmark)
                painter.drawLine(QPoint(7, 11), QPoint(10, 14))
                # Long line (right part of checkmark)
                painter.drawLine(QPoint(10, 14), QPoint(17, 7))
                painter.end()

        checkbox.paintEvent = paint_with_checkmark
        checkbox.stateChanged.connect(self.auto_save_settings)
        checkbox_layout.addWidget(checkbox)

        # Label
        label_widget = QLabel(label)
        label_widget.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #e8eaf0;
            background: transparent;
        """)
        checkbox_layout.addWidget(label_widget)
        checkbox_layout.addStretch()

        layout.addLayout(checkbox_layout)

        # Description
        if description:
            desc_label = QLabel(description)
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet("""
                font-size: 11px;
                color: #6b7280;
                background: transparent;
                padding-left: 36px;
            """)
            layout.addWidget(desc_label)

        parent.addWidget(frame)
        setattr(self, f"{config_key}_switch", checkbox)

    def browse_folder(self, config_key):
        """Открыть диалог выбора папки"""
        from PyQt6.QtWidgets import QFileDialog

        folder = QFileDialog.getExistingDirectory(self, "Выберите папку")
        if folder:
            entry = getattr(self, f"{config_key}_entry")
            entry.setText(folder)
            self.auto_save_settings()

    def auto_save_settings(self):
        """Автосохранение настроек"""
        try:
            # Folders
            if hasattr(self, 'input_folder_entry'):
                self.config['input_folder'] = self.input_folder_entry.text()
            if hasattr(self, 'output_folder_entry'):
                self.config['output_folder'] = self.output_folder_entry.text()
            if hasattr(self, 'music_folder_entry'):
                self.config['music_folder'] = self.music_folder_entry.text()

            # Instagram
            if hasattr(self, 'instagram_username_entry'):
                self.config['instagram_username'] = self.instagram_username_entry.text()
            if hasattr(self, 'instagram_password_entry'):
                self.config['instagram_password'] = self.instagram_password_entry.text()

            # Telegram
            if hasattr(self, 'telegram_token_entry'):
                self.config['telegram_token'] = self.telegram_token_entry.text()

            # Music switch
            if hasattr(self, 'add_music_switch'):
                self.config['add_music'] = self.add_music_switch.isChecked()

            # Copies
            if hasattr(self, 'copies_per_video_slider'):
                self.config['copies_per_video'] = self.copies_per_video_slider.value()

            # Angles
            if hasattr(self, 'angle_entries'):
                for angle, entry in self.angle_entries.items():
                    try:
                        self.config['angle_zoom_map'][str(angle)] = float(entry.text())
                    except:
                        pass

            # Video settings
            if hasattr(self, 'output_resolution_dropdown'):
                self.config['video_settings']['output_resolution'] = self.output_resolution_dropdown.currentText()
            if hasattr(self, 'video_codec_dropdown'):
                self.config['video_settings']['video_codec'] = self.video_codec_dropdown.currentText()
            if hasattr(self, 'video_preset_dropdown'):
                self.config['video_settings']['video_preset'] = self.video_preset_dropdown.currentText()
            if hasattr(self, 'video_crf_slider'):
                self.config['video_settings']['video_crf'] = self.video_crf_slider.value()
            if hasattr(self, 'audio_codec_dropdown'):
                self.config['video_settings']['audio_codec'] = self.audio_codec_dropdown.currentText()
            if hasattr(self, 'audio_bitrate_dropdown'):
                self.config['video_settings']['audio_bitrate'] = self.audio_bitrate_dropdown.currentText()
            if hasattr(self, 'pixel_format_dropdown'):
                self.config['video_settings']['pixel_format'] = self.pixel_format_dropdown.currentText()

            # Effects settings
            effects_sliders = [
                'mirror_probability', 'color_balance_probability',
                'brightness_contrast_probability', 'saturation_probability',
                'color_balance_range', 'brightness_range'
            ]
            for key in effects_sliders:
                slider_attr = f"{key}_slider"
                if hasattr(self, slider_attr):
                    slider = getattr(self, slider_attr)
                    step = 0.01 if 'range' in key else 0.1
                    self.config['effects_settings'][key] = slider.value() * step

            # Range entries
            range_keys = [('contrast_min', 'contrast_max'), ('saturation_min', 'saturation_max')]
            for min_key, max_key in range_keys:
                if hasattr(self, f"{min_key}_entry"):
                    try:
                        self.config['effects_settings'][min_key] = float(getattr(self, f"{min_key}_entry").text())
                    except:
                        pass
                if hasattr(self, f"{max_key}_entry"):
                    try:
                        self.config['effects_settings'][max_key] = float(getattr(self, f"{max_key}_entry").text())
                    except:
                        pass

            self.save_config()
        except Exception as e:
            print(f"Ошибка автосохранения: {e}")

    def update_stats(self):
        if hasattr(self, 'dashboard_stats'):
            # Подсчет видео
            input_count = 0
            music_count = 0

            if os.path.exists(self.config.get('input_folder', '')):
                input_count = len([f for f in os.listdir(self.config['input_folder'])
                                  if f.endswith(('.mp4', '.avi', '.mov', '.mkv'))])

            if os.path.exists(self.config.get('music_folder', '')):
                music_count = len([f for f in os.listdir(self.config['music_folder'])
                                  if f.endswith(('.mp3', '.wav', '.m4a'))])

            output_count = input_count * self.config.get('copies_per_video', 1)

            self.dashboard_stats['input'].setText(str(input_count))
            self.dashboard_stats['music'].setText(str(music_count))
            self.dashboard_stats['output'].setText(str(output_count))


def main():
    app = QApplication(sys.argv)
    window = VideoUniquifierApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QProgressBar, QStackedWidget, QLineEdit, QMessageBox, QCheckBox, QSizePolicy, QSizeGrip, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer, QDate, QThread, pyqtSignal, QSize
from PyQt5.QtGui import QFont, QIcon, QColor, QPalette, QFocusEvent
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import numpy as np
from database import *

# Определение пути к ресурсам
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Цветовая палитра
PRIMARY_BG = "#FFFFFF"    # Белый фон
SECONDARY_BG = "#F0F2F5"  # Светло-серый фон
ACCENT_COLOR = "#1877F2"  # Синий акцент (как на изображении)
FOCUS_COLOR = "#1877F2"   # Цвет фокуса
TEXT_COLOR = "#1C1E21"    # Темно-серый текст
BUTTON_COLOR = "#42B72A"  # Зеленый для кнопки
LINK_COLOR = "#1877F2"    # Синий для ссылок

# Шрифты
FONT_REGULAR = "Segoe UI"
FONT_BOLD = "Segoe UI Bold"

class MainApplicationWindow(QMainWindow):
    def __init__(self, user_name):
        super().__init__()
        self.user_name = user_name  # Сохраняем имя пользователя
        self.setWindowTitle("Structurize - Умный Планировщик Учебной Нагрузки")
        self.resize(1200, 800)
        self.setMinimumSize(900, 600)  # Минимальный размер окна
        
        # Центральная область с прокруткой
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("border: none; background: transparent;")
        
        central_widget = QWidget()
        scroll_area.setWidget(central_widget)
        self.setCentralWidget(scroll_area)
        
        # Основной сеточный лэйаут
        main_grid = QGridLayout(central_widget)
        main_grid.setSpacing(15)
        main_grid.setContentsMargins(20, 20, 20, 20)
        
        # Создание блоков
        block1 = self.create_block1()
        block2 = self.create_block2()
        block3 = self.create_block3()
        block4 = self.create_block4()
        block5 = self.create_block5()
        block6 = self.create_block6()
        
        # Размещение блоков в сетке
        main_grid.addWidget(block1, 0, 0)
        main_grid.addWidget(block2, 0, 1)
        main_grid.addWidget(block3, 1, 0)
        main_grid.addWidget(block4, 1, 1)
        main_grid.addWidget(block5, 2, 0)
        main_grid.addWidget(block6, 2, 1)
        
        # Настройка пропорций
        main_grid.setRowStretch(0, 2)
        main_grid.setRowStretch(1, 3)
        main_grid.setRowStretch(2, 2)
        main_grid.setColumnStretch(0, 1)
        main_grid.setColumnStretch(1, 1)
        
        # Таймер для обновления данных
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_data)
        self.update_timer.start(60000)  # Обновление каждую минуту
        
        # Инициализация данных
        self.update_data()
    
    def update_data(self):
        """Обновление данных на экране"""
        today = QDate.currentDate()
        day_name = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
        self.date_label.setText(f"Сегодня: {today.toString('dd.MM.yyyy')} ({day_name[today.dayOfWeek()-1]})")
    
    def create_block1(self):
        """Блок 1: Приветствие и статус"""
        block = QFrame()
        block.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(block)
        
        # Приветствие
        greeting = QLabel(f"Добрый день, {self.user_name}!")
        greeting.setStyleSheet("font-size: 20px; font-weight: bold; color: #1C1E21;")
        
        # Дата
        self.date_label = QLabel()
        self.date_label.setStyleSheet("font-size: 14px; color: #606770; margin-top: 5px;")
        
        # Статус нагрузки
        load_status = QLabel("Ваша текущая нагрузка:")
        load_status.setStyleSheet("font-size: 16px; color: #1C1E21; margin-top: 15px;")
        
        # Заглушка - нет данных
        no_data = QLabel("Нет данных о нагрузке")
        no_data.setStyleSheet("font-size: 14px; color: #606770; font-style: italic; margin-top: 5px;")
        
        # Рекомендация
        recommendation = QLabel("🔔 Добавьте задачи для анализа нагрузки")
        recommendation.setStyleSheet("font-size: 14px; color: #606770; margin-top: 5px;")
        
        # Кнопка добавления задач
        add_btn = QPushButton("Добавить задачи")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 14px;
                margin-top: 10px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
        """)
        add_btn.setCursor(Qt.PointingHandCursor)
        
        # Добавление элементов
        layout.addWidget(greeting)
        layout.addWidget(self.date_label)
        layout.addSpacing(10)
        layout.addWidget(load_status)
        layout.addWidget(no_data)
        layout.addWidget(recommendation)
        layout.addWidget(add_btn, alignment=Qt.AlignCenter)
        layout.addStretch()
        
        return block
    
    def create_block2(self):
        """Блок 2: Тепловая карта нагрузки"""
        block = QFrame()
        block.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(block)
        
        # Заголовок
        title = QLabel("Тепловая карта нагрузки")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1C1E21;")
        
        # Сообщение об отсутствии данных
        no_data = QLabel("Нет данных для отображения")
        no_data.setStyleSheet("""
            font-size: 14px; 
            color: #606770;
            font-style: italic;
            text-align: center;
            padding: 30px 0;
        """)
        no_data.setAlignment(Qt.AlignCenter)
        
        # Кнопка добавления задач
        add_btn = QPushButton("Добавить задачи")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
        """)
        add_btn.setCursor(Qt.PointingHandCursor)
        
        # Переключатель режимов
        mode_layout = QHBoxLayout()
        modes = ["Неделя", "Месяц", "Сессия"]
        for mode in modes:
            btn = QPushButton(mode)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #F0F2F5;
                    color: #1C1E21;
                    border-radius: 4px;
                    padding: 5px 10px;
                    font-size: 14px;
                    border: none;
                }
                QPushButton:hover {
                    background-color: #E4E6E9;
                }
            """)
            btn.setCursor(Qt.PointingHandCursor)
            mode_layout.addWidget(btn)
        
        # Добавление элементов
        layout.addWidget(title)
        layout.addWidget(no_data)
        layout.addWidget(add_btn, alignment=Qt.AlignCenter)
        layout.addLayout(mode_layout)
        
        return block
    
    def create_block3(self):
        """Блок 3: Приоритетные задачи"""
        block = QFrame()
        block.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(block)
        
        # Заголовок
        title = QLabel("Приоритетные задачи")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1C1E21; margin-bottom: 10px;")
        
        # Сообщение об отсутствии задач
        no_tasks = QLabel("Нет задач с высоким приоритетом")
        no_tasks.setStyleSheet("font-size: 14px; color: #606770; font-style: italic; margin-top: 20px;")
        
        # Кнопка добавления задачи
        add_btn = QPushButton("Добавить задачу")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 14px;
                margin-top: 15px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
        """)
        add_btn.setCursor(Qt.PointingHandCursor)
        
        # Добавление элементов
        layout.addWidget(title)
        layout.addWidget(no_tasks, alignment=Qt.AlignCenter)
        layout.addWidget(add_btn, alignment=Qt.AlignCenter)
        layout.addStretch()
        
        return block
    
    def create_block4(self):
        """Блок 4: Мотивация"""
        block = QFrame()
        block.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(block)
        
        # Заголовок
        title = QLabel("Мотивация")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1C1E21; margin-bottom: 10px;")
        
        # Сообщение об отсутствии данных
        no_data = QLabel("Нет данных о достижениях")
        no_data.setStyleSheet("""
            font-size: 14px; 
            color: #606770;
            font-style: italic;
            text-align: center;
            padding: 30px 0;
        """)
        
        # Кнопка начала работы
        start_btn = QPushButton("Начать использовать")
        start_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ECC71;
                color: white;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #27AE60;
            }
        """)
        start_btn.setCursor(Qt.PointingHandCursor)
        
        # Добавление элементов
        layout.addWidget(title)
        layout.addWidget(no_data)
        layout.addWidget(start_btn, alignment=Qt.AlignCenter)
        layout.addStretch()
        
        return block
    
    def create_block5(self):
        """Блок 5: Фокус-сессии"""
        block = QFrame()
        block.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(block)
        
        # Заголовок
        title = QLabel("Фокус-сессии")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1C1E21; margin-bottom: 10px;")
        
        # Сообщение об отсутствии сессий
        no_sessions = QLabel("Нет активных сессий")
        no_sessions.setStyleSheet("""
            font-size: 14px; 
            color: #606770;
            font-style: italic;
            text-align: center;
            padding: 20px 0;
        """)
        
        # Кнопка начала сессии
        start_btn = QPushButton("Начать сессию")
        start_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ECC71;
                color: white;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #27AE60;
            }
        """)
        start_btn.setCursor(Qt.PointingHandCursor)
        
        # Добавление элементов
        layout.addWidget(title)
        layout.addWidget(no_sessions, alignment=Qt.AlignCenter)
        layout.addWidget(start_btn, alignment=Qt.AlignCenter)
        layout.addStretch()
        
        return block
    
    def create_block6(self):
        """Блок 6: Быстрые действия"""
        block = QFrame()
        block.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(block)
        
        # Заголовок
        title = QLabel("Быстрые действия")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1C1E21; margin-bottom: 15px;")
        
        # Кнопки
        btn_layout = QHBoxLayout()
        
        add_task_btn = QPushButton("➕ Добавить задачу")
        add_task_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
        """)
        add_task_btn.setCursor(Qt.PointingHandCursor)
        
        analytics_btn = QPushButton("📊 Аналитика")
        analytics_btn.setStyleSheet("""
            QPushButton {
                background-color: #9B59B6;
                color: white;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #8E44AD;
            }
        """)
        analytics_btn.setCursor(Qt.PointingHandCursor)
        
        btn_layout.addWidget(add_task_btn)
        btn_layout.addWidget(analytics_btn)
        
        # Вторая строка кнопок
        btn_layout2 = QHBoxLayout()
        
        focus_btn = QPushButton("🎧 Начать фокус")
        focus_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ECC71;
                color: white;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #27AE60;
            }
        """)
        focus_btn.setCursor(Qt.PointingHandCursor)
        
        optimize_btn = QPushButton("🔄 Оптимизировать")
        optimize_btn.setStyleSheet("""
            QPushButton {
                background-color: #F39C12;
                color: white;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #D35400;
            }
        """)
        optimize_btn.setCursor(Qt.PointingHandCursor)
        
        btn_layout2.addWidget(focus_btn)
        btn_layout2.addWidget(optimize_btn)
        
        # Отзывы
        feedback_title = QLabel("Ваши отзывы")
        feedback_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1C1E21; margin-top: 20px;")
        
        feedback = QLabel("У вас пока нет оставленных отзывов")
        feedback.setStyleSheet("font-size: 14px; color: #606770; margin-top: 5px; font-style: italic;")
        feedback.setWordWrap(True)
        
        # Кнопка оставить отзыв
        feedback_btn = QPushButton("Оставить отзыв")
        feedback_btn.setStyleSheet("""
            QPushButton {
                background-color: #F0F2F5;
                color: #1C1E21;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 14px;
                margin-top: 10px;
            }
            QPushButton:hover {
                background-color: #E4E6E9;
            }
        """)
        feedback_btn.setCursor(Qt.PointingHandCursor)
        
        # Добавление элементов
        layout.addWidget(title)
        layout.addLayout(btn_layout)
        layout.addLayout(btn_layout2)
        layout.addWidget(feedback_title)
        layout.addWidget(feedback)
        layout.addWidget(feedback_btn, alignment=Qt.AlignCenter)
        layout.addStretch()
        
        return block
    
    def resizeEvent(self, event):
        """Адаптация интерфейса при изменении размера окна"""
        super().resizeEvent(event)
        
        # Адаптация размера шрифтов
        width = self.width()
        base_font_size = 14
        
        if width > 1400:
            font_size = base_font_size + 2
        elif width > 1000:
            font_size = base_font_size
        else:
            font_size = base_font_size - 2
            
        self.setStyleSheet(f"""
            QLabel {{
                font-size: {font_size}px;
            }}
            QPushButton {{
                font-size: {font_size}px;
            }}
        """)

class FocusLineEdit(QLineEdit):
    """Кастомное поле ввода с подсветкой при фокусе"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.normal_style = f"""
            QLineEdit {{
                background-color: {PRIMARY_BG};
                border: 1px solid #dddfe2;
                border-radius: 6px;
                padding: 12px 14px;
                font-size: 16px;
                font-family: {FONT_REGULAR};
                color: {TEXT_COLOR};
            }}
        """
        self.focus_style = f"""
            QLineEdit {{
                background-color: {PRIMARY_BG};
                border: 1px solid {FOCUS_COLOR};
                border-radius: 6px;
                padding: 12px 14px;
                font-size: 16px;
                font-family: {FONT_REGULAR};
                color: {TEXT_COLOR};
            }}
        """
        self.setStyleSheet(self.normal_style)
        
    def focusInEvent(self, event: QFocusEvent):
        super().focusInEvent(event)
        self.setStyleSheet(self.focus_style)
        
    def focusOutEvent(self, event: QFocusEvent):
        super().focusOutEvent(event)
        self.setStyleSheet(self.normal_style)

class PasswordLineEdit(QWidget):
    """Виджет поля ввода пароля с кнопкой показа/скрытия"""
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.line_edit = FocusLineEdit()
        self.line_edit.setEchoMode(QLineEdit.Password)
        self.line_edit.setPlaceholderText("Введите пароль")
        
        self.toggle_button = QPushButton()
        self.toggle_button.setCursor(Qt.PointingHandCursor)
        self.toggle_button.setStyleSheet("background: transparent; border: none; padding: 0;")
        self.toggle_button.setIcon(QIcon(resource_path("eye_off.png")))
        self.toggle_button.setIconSize(QSize(20, 20))
        self.toggle_button.clicked.connect(self.toggle_password_visibility)
        
        layout.addWidget(self.line_edit)
        layout.addWidget(self.toggle_button)
        
        self.show_password = False
        
    def toggle_password_visibility(self):
        self.show_password = not self.show_password
        if self.show_password:
            self.line_edit.setEchoMode(QLineEdit.Normal)
            self.toggle_button.setIcon(QIcon(resource_path("eye_on.png")))
        else:
            self.line_edit.setEchoMode(QLineEdit.Password)
            self.toggle_button.setIcon(QIcon(resource_path("eye_off.png")))
    
    def text(self):
        return self.line_edit.text()

class EmailThread(QThread):
    """Поток для отправки email, чтобы не блокировать GUI"""
    finished = pyqtSignal(bool)
    
    def __init__(self, email, code):
        super().__init__()
        self.email = email
        self.code = code
    
    def run(self):
        try:
            success = send_verification_email(self.email, self.code)
            self.finished.emit(success)
        except Exception as e:
            print(f"Ошибка отправки email: {str(e)}")
            self.finished.emit(False)

class RegistrationWindow(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        self.setStyleSheet(f"background-color: {PRIMARY_BG};")
        
        # Заголовок
        title = QLabel("Создать аккаунт")
        title.setStyleSheet(f"""
            font-size: 28px; 
            font-family: {FONT_BOLD};
            color: {TEXT_COLOR};
            margin-bottom: 10px;
        """)
        title.setAlignment(Qt.AlignCenter)
        
        # Ссылка "Уже есть аккаунт?"
        login_link_layout = QHBoxLayout()
        login_link_layout.addStretch()
        login_label = QLabel("Уже есть аккаунт?")
        login_label.setStyleSheet(f"font-size: 15px; font-family: {FONT_REGULAR}; color: {TEXT_COLOR};")
        login_btn = QPushButton("Войти")
        login_btn.setStyleSheet(f"""
            QPushButton {{
                background: none;
                color: {LINK_COLOR};
                font-family: {FONT_BOLD};
                font-size: 15px;
                padding: 0;
                border: none;
                text-decoration: none;
            }}
            QPushButton:hover {{
                text-decoration: underline;
            }}
        """)
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.clicked.connect(self.parent.show_login)
        login_link_layout.addWidget(login_label)
        login_link_layout.addWidget(login_btn)
        login_link_layout.addStretch()
        
        # Разделитель
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet(f"color: {SECONDARY_BG}; margin: 20px 0;")
        divider.setFixedHeight(1)
        
        # Поля ввода
        input_container = QWidget()
        input_layout = QVBoxLayout()
        input_layout.setSpacing(15)
        input_container.setLayout(input_layout)
        
        # Поле "Как вас называть?"
        name_label = QLabel("Как вас называть?")
        name_label.setStyleSheet(f"""
            font-size: 16px; 
            font-family: {FONT_REGULAR};
            color: {TEXT_COLOR};
            margin-bottom: 5px;
        """)
        self.name_input = FocusLineEdit()
        self.name_input.setPlaceholderText("Введите ваше имя")
        
        # Поле "Ваша почта?"
        email_label = QLabel("Ваша почта?")
        email_label.setStyleSheet(f"""
            font-size: 16px; 
            font-family: {FONT_REGULAR};
            color: {TEXT_COLOR};
            margin-bottom: 5px;
        """)
        self.email_input = FocusLineEdit()
        self.email_input.setPlaceholderText("Введите email адрес")
        
        # Поле "Пароль"
        password_label = QLabel("Создайте пароль")
        password_label.setStyleSheet(f"""
            font-size: 16px; 
            font-family: {FONT_REGULAR};
            color: {TEXT_COLOR};
            margin-bottom: 5px;
        """)
        self.password_input = PasswordLineEdit()
        
        # Подсказка для пароля
        password_hint = QLabel("Используйте 8 или более символов, включая буквы, цифры и символы")
        password_hint.setStyleSheet(f"""
            font-size: 13px; 
            font-family: {FONT_REGULAR};
            color: #606770;
            margin-top: 5px;
        """)
        
        # Чекбокс согласия
        self.agree_checkbox = QCheckBox("Создавая аккаунт, вы соглашаетесь с Условиями использования и Политикой конфиденциальности.")
        self.agree_checkbox.setStyleSheet(f"""
            QCheckBox {{
                font-size: 13px; 
                font-family: {FONT_REGULAR};
                color: #606770;
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
            }}
        """)
        
        # Кнопка регистрации
        self.register_btn = QPushButton("Создать аккаунт")
        self.register_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BUTTON_COLOR};
                color: white;
                border-radius: 6px;
                padding: 12px;
                font-size: 18px;
                font-family: {FONT_BOLD};
                border: none;
                margin-top: 15px;
            }}
            QPushButton:hover {{
                background-color: #36A420;
            }}
            QPushButton:disabled {{
                background-color: #c9ccd0;
            }}
        """)
        self.register_btn.setCursor(Qt.PointingHandCursor)
        self.register_btn.clicked.connect(self.register)
        
        # Добавление элементов
        input_layout.addWidget(name_label)
        input_layout.addWidget(self.name_input)
        input_layout.addWidget(email_label)
        input_layout.addWidget(self.email_input)
        input_layout.addWidget(password_label)
        input_layout.addWidget(self.password_input)
        input_layout.addWidget(password_hint)
        input_layout.addWidget(self.agree_checkbox)
        input_layout.addWidget(self.register_btn)
        
        # Добавление в основной лэйаут
        layout.addWidget(title)
        layout.addLayout(login_link_layout)
        layout.addWidget(divider)
        layout.addWidget(input_container)
        
        self.setLayout(layout)
    
    def register(self):
        email = self.email_input.text().strip()
        password = self.password_input.text()
        name = self.name_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "Пожалуйста, введите ваше имя!")
            return
            
        if not email or '@' not in email:
            QMessageBox.warning(self, "Ошибка", "Пожалуйста, введите корректный email адрес!")
            return
            
        if len(password) < 8:
            QMessageBox.warning(self, "Ошибка", "Пароль должен быть не менее 8 символов!")
            return
            
        if not self.agree_checkbox.isChecked():
            QMessageBox.warning(self, "Ошибка", "Вы должны согласиться с Условиями использования и Политикой конфиденциальности!")
            return
            
        try:
            # Передаем name первым параметром
            verification_code = register_user(name, email, password)
            
            if verification_code is None:
                QMessageBox.warning(self, "Ошибка", "Этот email уже зарегистрирован!")
                return
                
            # Показать загрузочный индикатор
            self.parent.show_loading("Отправка кода подтверждения...")
            
            # Запуск потока для отправки email
            self.email_thread = EmailThread(email, verification_code)
            self.email_thread.finished.connect(self.handle_email_result)
            self.email_thread.start()
            
        except Exception as e:
            QMessageBox.warning(
                self, 
                "Ошибка регистрации", 
                f"Произошла ошибка: {str(e)}"
            )
            QMessageBox.warning(self, "Ошибка", "Этот email уже зарегистрирован!")
            return

    def handle_email_result(self, success):
        self.parent.hide_loading()
        if success:
            self.parent.show_verification()
        else:
            QMessageBox.warning(
                self, "Ошибка", 
                "Не удалось отправить email. Проверьте подключение к интернету и попробуйте снова."
            )

class VerificationWindow(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        self.setStyleSheet(f"background-color: {PRIMARY_BG};")
        
        title = QLabel("Подтвердите вашу почту")
        title.setStyleSheet(f"""
            font-size: 28px; 
            font-family: {FONT_BOLD};
            color: {TEXT_COLOR};
            margin-bottom: 10px;
        """)
        title.setAlignment(Qt.AlignCenter)
        
        info_label = QLabel(
            "Мы отправили код подтверждения на ваш email адрес.\n"
            "Пожалуйста, проверьте ваш почтовый ящик и введите код ниже."
        )
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet(f"""
            font-size: 16px; 
            font-family: {FONT_REGULAR};
            color: {TEXT_COLOR};
        """)
        
        self.code_input = FocusLineEdit()
        self.code_input.setPlaceholderText("Введите код подтверждения")
        
        # Кнопки
        button_style = f"""
            QPushButton {{
                background-color: {ACCENT_COLOR};
                color: white;
                border-radius: 6px;
                padding: 12px;
                font-size: 18px;
                font-family: {FONT_BOLD};
                border: none;
                margin-top: 15px;
            }}
            QPushButton:hover {{
                background-color: #166FE5;
            }}
        """
        
        self.verify_btn = QPushButton("Подтвердить email")
        self.verify_btn.setStyleSheet(button_style)
        self.verify_btn.setCursor(Qt.PointingHandCursor)
        self.verify_btn.clicked.connect(self.verify)
        
        resend_layout = QHBoxLayout()
        resend_layout.addStretch()
        resend_label = QLabel("Не получили код?")
        resend_label.setStyleSheet(f"font-size: 15px; font-family: {FONT_REGULAR}; color: {TEXT_COLOR};")
        resend_btn = QPushButton("Отправить снова")
        resend_btn.setStyleSheet(f"""
            QPushButton {{
                background: none;
                color: {LINK_COLOR};
                font-family: {FONT_BOLD};
                font-size: 15px;
                padding: 0;
                border: none;
                text-decoration: none;
            }}
            QPushButton:hover {{
                text-decoration: underline;
            }}
        """)
        resend_btn.setCursor(Qt.PointingHandCursor)
        resend_btn.clicked.connect(self.resend_code)
        resend_layout.addWidget(resend_label)
        resend_layout.addWidget(resend_btn)
        resend_layout.addStretch()
        
        layout.addWidget(title)
        layout.addWidget(info_label)
        layout.addWidget(self.code_input)
        layout.addWidget(self.verify_btn)
        layout.addLayout(resend_layout)
        
        self.setLayout(layout)
    
    def verify(self):
        code = self.code_input.text().strip()
        if not code:
            QMessageBox.warning(self, "Ошибка", "Пожалуйста, введите код подтверждения!")
            return
            
        if verify_email(code):
            QMessageBox.information(self, "Успех", "Ваша почта успешно подтверждена! Теперь вы можете войти.")
            self.parent.show_login()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный код подтверждения!")
    
    def resend_code(self):
        # В реальном приложении здесь была бы логика получения email из БД
        QMessageBox.information(self, "Информация", "Новый код был отправлен на вашу почту")
        # Здесь должен быть вызов функции повторной отправки

class LoginWindow(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        self.setStyleSheet(f"background-color: {PRIMARY_BG};")
        
        title = QLabel("Войдите в ваш аккаунт")
        title.setStyleSheet(f"""
            font-size: 28px; 
            font-family: {FONT_BOLD};
            color: {TEXT_COLOR};
            margin-bottom: 10px;
        """)
        title.setAlignment(Qt.AlignCenter)
        
        # Поля ввода
        input_container = QWidget()
        input_layout = QVBoxLayout()
        input_layout.setSpacing(15)
        input_container.setLayout(input_layout)
        
        email_label = QLabel("Email")
        email_label.setStyleSheet(f"""
            font-size: 16px; 
            font-family: {FONT_REGULAR};
            color: {TEXT_COLOR};
            margin-bottom: 5px;
        """)
        self.email_input = FocusLineEdit()
        self.email_input.setPlaceholderText("Введите email адрес")
        
        password_label = QLabel("Пароль")
        password_label.setStyleSheet(f"""
            font-size: 16px; 
            font-family: {FONT_REGULAR};
            color: {TEXT_COLOR};
            margin-bottom: 5px;
        """)
        self.password_input = PasswordLineEdit()
        
        # Ссылка "Забыли пароль?"
        forgot_password = QPushButton("Забыли пароль?")
        forgot_password.setStyleSheet(f"""
            QPushButton {{
                background: none;
                color: {LINK_COLOR};
                font-family: {FONT_REGULAR};
                font-size: 14px;
                padding: 0;
                border: none;
                text-align: left;
                text-decoration: none;
            }}
            QPushButton:hover {{
                text-decoration: underline;
            }}
        """)
        forgot_password.setCursor(Qt.PointingHandCursor)
        
        # Кнопка входа
        self.login_btn = QPushButton("Войти")
        self.login_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT_COLOR};
                color: white;
                border-radius: 6px;
                padding: 12px;
                font-size: 18px;
                font-family: {FONT_BOLD};
                border: none;
                margin-top: 15px;
            }}
            QPushButton:hover {{
                background-color: #166FE5;
            }}
        """)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self.login)
        
        # Разделитель
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet(f"color: {SECONDARY_BG}; margin: 20px 0;")
        divider.setFixedHeight(1)
        
        # Ссылка "Создать аккаунт"
        create_account_layout = QHBoxLayout()
        create_account_layout.addStretch()
        create_account_label = QLabel("Нет аккаунта?")
        create_account_label.setStyleSheet(f"font-size: 15px; font-family: {FONT_REGULAR}; color: {TEXT_COLOR};")
        create_account_btn = QPushButton("Создать аккаунт")
        create_account_btn.setStyleSheet(f"""
            QPushButton {{
                background: none;
                color: {LINK_COLOR};
                font-family: {FONT_BOLD};
                font-size: 15px;
                padding: 0;
                border: none;
                text-decoration: none;
            }}
            QPushButton:hover {{
                text-decoration: underline;
            }}
        """)
        create_account_btn.setCursor(Qt.PointingHandCursor)
        create_account_btn.clicked.connect(self.parent.show_registration)
        create_account_layout.addWidget(create_account_label)
        create_account_layout.addWidget(create_account_btn)
        create_account_layout.addStretch()
        
        # Добавление элементов
        input_layout.addWidget(email_label)
        input_layout.addWidget(self.email_input)
        input_layout.addWidget(password_label)
        input_layout.addWidget(self.password_input)
        input_layout.addWidget(forgot_password)
        input_layout.addWidget(self.login_btn)
        
        # Добавление в основной лэйаут
        layout.addWidget(title)
        layout.addWidget(input_container)
        layout.addWidget(divider)
        layout.addLayout(create_account_layout)
        
        self.setLayout(layout)
    
    def login(self):
        email = self.email_input.text().strip()
        password = self.password_input.text()
        
        if authenticate_user(email, password):
            user_name = get_user_name(email)
            # Создаем и показываем главное окно приложения
            self.main_app = MainApplicationWindow(user_name)
            self.main_app.show()

            auth_window = self.parent
            if auth_window:
            # Закрываем окно авторизации с небольшой задержкой
                QTimer.singleShot(300, lambda: self.parent.close() if self.parent else None)
            else:
                QMessageBox.warning(
                    self, "Ошибка", 
                    "Неверный email или пароль. Пожалуйста, попробуйте снова."
                )

class LoadingWidget(QWidget):
    """Виджет загрузки"""
    def __init__(self, text=""):
        super().__init__()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        
        # Простой текст без анимации
        self.label = QLabel(text)
        self.label.setStyleSheet(f"""
            font-size: 16px; 
            font-family: {FONT_REGULAR};
            color: {TEXT_COLOR};
            margin-top: 15px;
        """)
        
        layout.addWidget(self.label)
        self.setLayout(layout)
        self.setStyleSheet(f"""
            background-color: rgba(255, 255, 255, 220); 
            border-radius: 10px;
            padding: 20px;
        """)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Authorization window")
        self.resize(500, 700)
        
        # Центральный виджет со стеком
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.central_widget.setStyleSheet(f"background-color: {PRIMARY_BG};")
        
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Виджет для отображения загрузки
        self.loading_widget = LoadingWidget()
        self.loading_widget.hide()
        
        # Стек для переключения окон
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet(f"background-color: {PRIMARY_BG};")
        
        self.main_layout.addWidget(self.stacked_widget)
        self.main_layout.addWidget(self.loading_widget)
        
        # Создание окон
        self.login_window = LoginWindow(self)
        self.registration_window = RegistrationWindow(self)
        self.verification_window = VerificationWindow(self)
        
        # Добавление в стек
        self.stacked_widget.addWidget(self.login_window)
        self.stacked_widget.addWidget(self.registration_window)
        self.stacked_widget.addWidget(self.verification_window)
        
        # Показать окно логина по умолчанию
        self.show_login()
    
    def show_loading(self, text):
        self.loading_widget.label.setText(text)
        self.loading_widget.show()
        QApplication.processEvents()
    
    def hide_loading(self):
        self.loading_widget.hide()
    
    def show_login(self):
        self.stacked_widget.setCurrentWidget(self.login_window)
        self.login_window.email_input.clear()
        self.login_window.password_input.line_edit.clear()
        self.login_window.password_input.toggle_button.setIcon(QIcon(resource_path("eye_off.png")))
    
    def show_registration(self):
        self.stacked_widget.setCurrentWidget(self.registration_window)
        self.registration_window.name_input.clear()
        self.registration_window.email_input.clear()
        self.registration_window.password_input.line_edit.clear()
        self.registration_window.password_input.toggle_button.setIcon(QIcon(resource_path("eye_off.png")))
        self.registration_window.agree_checkbox.setChecked(False)
    
    def show_verification(self):
        self.stacked_widget.setCurrentWidget(self.verification_window)
        self.verification_window.code_input.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Установка глобальных стилей
    app.setStyleSheet(f"""
        * {{
            font-family: '{FONT_REGULAR}';
        }}
        
        QMainWindow {{
            background-color: {PRIMARY_BG};
        }}
        
        QMessageBox {{
            background-color: {PRIMARY_BG};
            border-radius: 8px;
        }}
        
        QMessageBox QLabel {{
            color: {TEXT_COLOR};
            font-size: 14px;
            font-family: {FONT_REGULAR};
        }}
        
        QMessageBox QPushButton {{
            background-color: {ACCENT_COLOR};
            color: white;
            border-radius: 6px;
            padding: 8px 16px;
            font-size: 14px;
            font-family: {FONT_BOLD};
            min-width: 80px;
        }}
        
        QMessageBox QPushButton:hover {{
            background-color: #166FE5;
        }}
    """)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
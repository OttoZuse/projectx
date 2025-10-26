from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QComboBox, QLineEdit, QPushButton, 
    QTableWidget, QTableWidgetItem, QTextEdit, 
    QGroupBox, QFormLayout, QSpinBox
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Симулятор клиентских портретов АЗС")
        self.resize(1200, 800)
        
        # Создаем центральный виджет и главный layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Создаем левую и правую панели
        left_panel = self.create_left_panel()
        right_panel = self.create_right_panel()
        
        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(right_panel, 2)
    
    def create_left_panel(self):
        """Создание левой панели с параметрами генерации"""
        group_box = QGroupBox("Параметры генерации")
        layout = QFormLayout()
        
        # Создаем и сохраняем виджеты как атрибуты класса
        self.weather_combo = QComboBox()
        self.time_combo = QComboBox()
        self.season_combo = QComboBox()
        self.location_combo = QComboBox()
        self.clients_spin = QSpinBox()
        self.clients_spin.setRange(1, 10000)
        self.clients_spin.setValue(1000)
        
        # Добавляем виджеты в layout
        layout.addRow("Погода:", self.weather_combo)
        layout.addRow("Время:", self.time_combo)
        layout.addRow("Сезон:", self.season_combo)
        layout.addRow("Локация:", self.location_combo)
        layout.addRow("Количество клиентов:", self.clients_spin)
        
        # Кнопка генерации
        self.generate_btn = QPushButton("Сгенерировать портреты")
        layout.addRow(self.generate_btn)
        
        # Группа управления акциями
        actions_group = QGroupBox("Управление акциями")
        actions_layout = QVBoxLayout()
        
        self.action_combo = QComboBox()
        self.add_action_btn = QPushButton("Добавить акцию")
        self.edit_action_btn = QPushButton("Редактировать акцию")
        self.remove_action_btn = QPushButton("Удалить акцию")
        self.analyze_btn = QPushButton("Анализировать эффект")
        
        actions_layout.addWidget(QLabel("Выбрать акцию:"))
        actions_layout.addWidget(self.action_combo)
        actions_layout.addWidget(self.add_action_btn)
        actions_layout.addWidget(self.edit_action_btn)
        actions_layout.addWidget(self.remove_action_btn)
        actions_layout.addWidget(self.analyze_btn)
        
        actions_group.setLayout(actions_layout)
        layout.addRow(actions_group)
        
        group_box.setLayout(layout)
        return group_box
    
    def create_right_panel(self):
        """Создание правой панели с результатами"""
        group_box = QGroupBox("Результаты")
        layout = QVBoxLayout()
        
        # Таблица портретов
        layout.addWidget(QLabel("Портреты клиентов:"))
        self.portraits_table = QTableWidget()
        self.portraits_table.setColumnCount(7)
        self.portraits_table.setHorizontalHeaderLabels([
            "Тип", "Возраст", "Пол", "Платежеспособность",
            "Готовность", "Score", "Поведение"
        ])
        layout.addWidget(self.portraits_table)
        
        # Результаты анализа
        layout.addWidget(QLabel("Результаты анализа:"))
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        layout.addWidget(self.results_text)
        
        # Таблица гипотез
        layout.addWidget(QLabel("Матрица гипотез:"))
        self.hypothesis_table = QTableWidget()
        self.hypothesis_table.setColumnCount(6)
        self.hypothesis_table.setHorizontalHeaderLabels([
            "Гипотеза", "Целевая группа", "Акция",
            "Ожидаемый рост", "План эксперимента", "Метрики"
        ])
        layout.addWidget(self.hypothesis_table)
        
        group_box.setLayout(layout)
        return group_box
import sys
from PySide6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox,
    QTableWidgetItem
)
from ui_main import MainWindow
import PO
import pandas as pd

class ActionDialog(QDialog):
    def __init__(self, parent=None, action_data=None):
        super().__init__(parent)
        self.setWindowTitle("Управление акцией")
        self.setup_ui()
        
        if action_data:
            self.name_edit.setText(action_data[0])
            self.mult_edit.setText(str(action_data[1]))
            self.prob_edit.setText(str(action_data[2]))
            self.types_edit.setText(", ".join(action_data[3]))
            self.name_edit.setEnabled(False)
    
    def setup_ui(self):
        layout = QFormLayout(self)
        
        self.name_edit = QLineEdit()
        self.mult_edit = QLineEdit()
        self.prob_edit = QLineEdit()
        self.types_edit = QLineEdit()
        
        layout.addRow("Название:", self.name_edit)
        layout.addRow("Множитель готовности:", self.mult_edit)
        layout.addRow("Доп. вероятность:", self.prob_edit)
        layout.addRow("Целевые типы (через запятую):", self.types_edit)
        
        buttons = QVBoxLayout()
        ok_button = QPushButton("OK")
        cancel_button = QPushButton("Отмена")
        ok_button.clicked.connect(self.accept)
        cancel_button.clicked.connect(self.reject)
        buttons.addWidget(ok_button)
        buttons.addWidget(cancel_button)
        layout.addRow(buttons)
    
    def get_data(self):
        return {
            'name': self.name_edit.text().strip(),
            'readiness_mult': float(self.mult_edit.text()),
            'extra_prob': float(self.prob_edit.text()),
            'affected_types': [t.strip() for t in self.types_edit.text().split(',')]
        }

class App(MainWindow):
    def __init__(self):
        super().__init__()
        self.setup_data()
        self.connect_signals()
    
    def setup_data(self):
        """Инициализация данных в комбобоксах"""
        # Заполняем комбобоксы данными
        self.weather_combo.addItems(PO.WEATHER_OPTIONS)
        self.time_combo.addItems([ti[0] for ti in PO.TIME_INTERVALS])
        self.season_combo.addItems(PO.SEASON_OPTIONS)
        self.location_combo.addItems(PO.LOCATION_OPTIONS)
        
        # Обновляем список акций
        self.update_actions_list()
    
    def connect_signals(self):
        """Подключение сигналов к слотам"""
        self.generate_btn.clicked.connect(self.generate_data)
        self.analyze_btn.clicked.connect(self.analyze_action)
        self.add_action_btn.clicked.connect(self.add_action)
        self.edit_action_btn.clicked.connect(self.edit_action)
        self.remove_action_btn.clicked.connect(self.remove_action)
    
    def update_actions_list(self):
        """Обновление списка акций в комбобоксе"""
        self.action_combo.clear()
        actions = PO.promotion_manager.get_actions()
        self.action_combo.addItems(actions.keys())
    
    def generate_data(self):
        """Генерация данных и отображение их в таблице"""
        try:
            n_clients = self.clients_spin.value()
            weather = self.weather_combo.currentText()
            time_interval = self.time_combo.currentText()
            season = self.season_combo.currentText()
            location = self.location_combo.currentText()
            
            # Генерируем данные
            df = PO.generate_client_portraits(
                n_clients, weather, time_interval, season, location
            )
            
            # Отображаем в таблице
            self.portraits_table.setRowCount(len(df))
            for row, (_, data) in enumerate(df.iterrows()):
                for col, value in enumerate(data):
                    item = QTableWidgetItem(str(value))
                    self.portraits_table.setItem(row, col, item)
            
            self.portraits_table.resizeColumnsToContents()
            
            # Обновляем матрицу гипотез на основе сгенерированных данных
            df['время'] = time_interval  # Добавляем информацию о времени
            hypothesis = PO.generate_hypothesis_matrix(df)
            self.hypothesis_table.setRowCount(len(hypothesis))
            for row, h in enumerate(hypothesis):
                cols = ['гипотеза', 'целевая группа', 'фича/акция', 
                       'ожидаемый рост score (%)', 'план эксперимента', 
                       'метрики валидации']
                for col, key in enumerate(cols):
                    item = QTableWidgetItem(str(h[key]))
                    self.hypothesis_table.setItem(row, col, item)
            self.hypothesis_table.resizeColumnsToContents()
            
            self.hypothesis_table.resizeColumnsToContents()
            
            QMessageBox.information(self, "Успех", 
                                  f"Сгенерировано {n_clients} портретов клиентов")
            
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))
    
    def analyze_action(self):
        """Анализ выбранной акции"""
        try:
            action = self.action_combo.currentText()
            if not action:
                raise ValueError("Выберите акцию для анализа")
            
            # Собираем данные из таблицы
            data = []
            for row in range(self.portraits_table.rowCount()):
                row_data = {
                    'тип': self.portraits_table.item(row, 0).text(),
                    'возраст': int(self.portraits_table.item(row, 1).text()),
                    'пол': self.portraits_table.item(row, 2).text(),
                    'коэффициент платежеспособности': 
                        float(self.portraits_table.item(row, 3).text()),
                    'готовность к тратам (баллы)': 
                        float(self.portraits_table.item(row, 4).text()),
                    'базовый score': float(self.portraits_table.item(row, 5).text()),
                    'поведение': self.portraits_table.item(row, 6).text()
                }
                data.append(row_data)
            
            import pandas as pd
            df = pd.DataFrame(data)
            analysis = PO.analyze_behavior_with_action(df, action)
            
            # Форматируем и отображаем результаты
            results = [
                f"Анализ акции '{action}':",
                f"Общий score без акции: {analysis['общий score без акции']}",
                f"Общий score с акцией: {analysis['общий score с акцией']}",
                f"Работоспособность (рост %): {analysis['работоспособность (рост %)']}%",
                f"Количество доп. действий: {analysis['количество доп. действий']}",
                "\nСредний score по типам клиентов:"
            ]
            
            for client_type, score in analysis['средний score по типам'].items():
                results.append(f"- {client_type}: {score}")
            
            self.results_text.setText("\n".join(results))
            
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))
    
    def add_action(self):
        """Добавление новой акции"""
        dialog = ActionDialog(self)
        if dialog.exec() == QDialog.Accepted:
            try:
                data = dialog.get_data()
                PO.promotion_manager.add_action(
                    data['name'],
                    data['readiness_mult'],
                    data['extra_prob'],
                    data['affected_types']
                )
                self.update_actions_list()
                QMessageBox.information(self, "Успех", "Акция добавлена")
            except Exception as e:
                QMessageBox.warning(self, "Ошибка", str(e))
    
    def edit_action(self):
        """Редактирование существующей акции"""
        action_name = self.action_combo.currentText()
        if not action_name:
            QMessageBox.warning(self, "Ошибка", "Выберите акцию для редактирования")
            return
        
        action = PO.promotion_manager.get_actions()[action_name]
        dialog = ActionDialog(
            self, 
            (action_name, action['readiness_mult'], 
             action['extra_prob'], action['affected_types'])
        )
        
        if dialog.exec() == QDialog.Accepted:
            try:
                data = dialog.get_data()
                PO.promotion_manager.update_action(
                    action_name,
                    readiness_mult=data['readiness_mult'],
                    extra_prob=data['extra_prob'],
                    affected_types=data['affected_types']
                )
                self.update_actions_list()
                QMessageBox.information(self, "Успех", "Акция обновлена")
            except Exception as e:
                QMessageBox.warning(self, "Ошибка", str(e))
    
    def remove_action(self):
        """Удаление акции"""
        action_name = self.action_combo.currentText()
        if not action_name:
            QMessageBox.warning(self, "Ошибка", "Выберите акцию для удаления")
            return
        
        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Вы уверены, что хотите удалить акцию '{action_name}'?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                PO.promotion_manager.remove_action(action_name)
                self.update_actions_list()
                QMessageBox.information(self, "Успех", "Акция удалена")
            except Exception as e:
                QMessageBox.warning(self, "Ошибка", str(e))

def main():
    app = QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
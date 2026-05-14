import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout,
                             QHBoxLayout, QPushButton, QListWidget,
                             QTextEdit, QLabel, QWidget, QLineEdit,
                             QMessageBox, QFormLayout, QGroupBox)
from PyQt6.QtCore import Qt
from app import app, db
from models import ChickenBreed


class AdminWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Админка: Яичные породы кур")
        self.setGeometry(100, 100, 900, 600)
        self.current_breed_id = None
        self.init_ui()
        self.load_breeds()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Основной макет — горизонтальный сплит между списком и формой
        main_layout = QHBoxLayout(central_widget)

        # Левая часть — список пород
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        list_label = QLabel("Список пород:")
        self.breed_list = QListWidget()
        self.breed_list.itemClicked.connect(self.display_breed)

        self.refresh_btn = QPushButton("Обновить список")
        self.refresh_btn.clicked.connect(self.load_breeds)

        left_layout.addWidget(list_label)
        left_layout.addWidget(self.breed_list)
        left_layout.addWidget(self.refresh_btn)

        # Правая часть — форма редактирования
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        form_group = QGroupBox("Данные породы")
        form_layout = QFormLayout(form_group)

        self.name_edit = QLineEdit()
        self.origin_edit = QLineEdit()
        self.egg_prod_edit = QLineEdit()
        self.egg_weight_edit = QLineEdit()
        self.desc_edit = QTextEdit()
        self.image_url_edit = QLineEdit()

        form_layout.addRow("Название:", self.name_edit)
        form_layout.addRow("Происхождение:", self.origin_edit)
        form_layout.addRow("Яйценоскость (в год):", self.egg_prod_edit)
        form_layout.addRow("Вес яйца (г):", self.egg_weight_edit)
        form_layout.addRow("Описание:", self.desc_edit)
        form_layout.addRow("URL изображения:", self.image_url_edit)

        # Кнопки действий
        button_layout = QHBoxLayout()
        self.save_btn = QPushButton("Сохранить изменения")
        self.save_btn.clicked.connect(self.save_breed)
        self.add_btn = QPushButton("Добавить новую породу")
        self.add_btn.clicked.connect(self.add_breed)
        self.delete_btn = QPushButton("Удалить породу")
        self.delete_btn.clicked.connect(self.delete_breed)

        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.delete_btn)

        right_layout.addWidget(form_group)
        right_layout.addLayout(button_layout)

        # Добавляем панели в основной макет
        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(right_panel, 2)

    def load_breeds(self):
        """Загружает список пород в виджет списка"""
        self.breed_list.clear()
        with app.app_context():
            breeds = ChickenBreed.query.all()
            for breed in breeds:
                self.breed_list.addItem(f"{breed.id}. {breed.name}")

    def display_breed(self, item):
        """Отображает данные выбранной породы в форме"""
        breed_id = int(item.text().split('.')[0])
        self.current_breed_id = breed_id

        with app.app_context():
            breed = ChickenBreed.query.get(breed_id)
            if breed:
                self.name_edit.setText(breed.name)
                self.origin_edit.setText(breed.origin)
                self.egg_prod_edit.setText(str(breed.egg_production))
                self.egg_weight_edit.setText(str(breed.egg_weight))
                self.desc_edit.setPlainText(breed.description)
                self.image_url_edit.setText(breed.image_url)

    def save_breed(self):
        """Сохраняет изменения в существующей породе"""
        if self.current_breed_id is None:
            QMessageBox.warning(self, "Ошибка", "Выберите породу для редактирования")
            return

        try:
            with app.app_context():
                breed = ChickenBreed.query.get(self.current_breed_id)
                if breed:
                    breed.name = self.name_edit.text()
                    breed.origin = self.origin_edit.text()
                    breed.egg_production = int(self.egg_prod_edit.text())
                    breed.egg_weight = float(self.egg_weight_edit.text())
                    breed.description = self.desc_edit.toPlainText()
                    breed.image_url = self.image_url_edit.text()

            db.session.commit()
            QMessageBox.information(self, "Успех", "Данные успешно сохранены")
            self.load_breeds()  # Обновляем список
        except ValueError as e:
            QMessageBox.critical(self, "Ошибка ввода", "Проверьте корректность числовых полей")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить: {str(e)}")

    def add_breed(self):
        """Добавляет новую породу"""
        try:
            with app.app_context():
                new_breed = ChickenBreed(
                    name=self.name_edit.text(),
                    origin=self.origin_edit.text(),
                    egg_production=int(self.egg_prod_edit.text()),
                    egg_weight=float(self.egg_weight_edit.text()),
                    description=self.desc_edit.toPlainText(),
            image_url=self.image_url_edit.text()
                )
                db.session.add(new_breed)
                db.session.commit()
                QMessageBox.information(self, "Успех", "Новая порода добавлена")
                self.load_breeds()  # Обновляем список
                # Очищаем форму
                self.clear_form()
        except ValueError as e:
            QMessageBox.critical(self, "Ошибка ввода", "Проверьте корректность числовых полей")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить: {str(e)}")

    def delete_breed(self):
        """Удаляет выбранную породу"""
        if self.current_breed_id is None:
            QMessageBox.warning(self, "Ошибка", "Выберите породу для удаления")
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            "Вы уверены, что хотите удалить эту породу?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                with app.app_context():
                    breed = ChickenBreed.query.get(self.current_breed_id)
                    if breed:
                        db.session.delete(breed)
                        db.session.commit()
                        QMessageBox.information(self, "Успех", "Порода удалена")
                        self.load_breeds()  # Обновляем список
                        self.clear_form()  # Очищаем форму
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить: {str(e)}")

    def clear_form(self):
        """Очищает форму ввода"""
        self.name_edit.clear()
        self.origin_edit.clear()
        self.egg_prod_edit.clear()
        self.egg_weight_edit.clear()
        self.desc_edit.clear()
        self.image_url_edit.clear()
        self.current_breed_id = None  # Сбрасываем ID текущей породы


def main():
    """Основная функция для запуска приложения"""
    app_qt = QApplication(sys.argv)
    window = AdminWindow()
    window.show()
    sys.exit(app_qt.exec())


if __name__ == '__main__':
    main()
import sys, json
from PyQt6 import QtCore, QtGui
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout,
    QGraphicsDropShadowEffect, QPushButton, QTableWidget, QTableWidgetItem, QGridLayout,
    QHeaderView
)
from PyQt6.QtGui import QColor, QMovie, QFont, QPixmap
from PyQt6.QtCore import QSize, Qt, QProcess, QTimer, QPropertyAnimation, QEasingCurve

class HollowButton(QPushButton):
    def __init__(self, text):
        super().__init__(text)
        self.setFont(QFont("Century Gothic", 10, QFont.Weight.Bold))
        self.setStyleSheet("""
            QPushButton {
                color: white;
                background-color: #1d1f25;
                border: 2px solid #4c6ef5;
                border-radius: 10px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #293040;
                border-color: #74c0fc;
            }
        """)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setColor(QColor("#74c0fc"))
        self.shadow.setBlurRadius(20)
        self.shadow.setOffset(0)
        self.setGraphicsEffect(self.shadow)

class LabSelector(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Меню лабораторных работ")
        self.setGeometry(200, 100, 900, 500)

        self.background_label = QLabel(self)
        movie = QMovie("backmenu.gif")
        self.background_label.setMovie(movie)
        self.background_label.setScaledContents(True)
        movie.start()

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        self.setLayout(main_layout)

        left_layout = QVBoxLayout()
        right_layout = QVBoxLayout()
        for i in range(6):
            btn = HollowButton(f"Лабораторная работа №{i + 1}")
            btn.clicked.connect(lambda checked, n=i + 1: self.open_lab(n))
            if i < 3:
                left_layout.addWidget(btn)
            else:
                right_layout.addWidget(btn)

        main_layout.addLayout(left_layout)
        main_layout.addStretch()
        main_layout.addLayout(right_layout)

        self.lab1_widget = None
        self.lab2_widget = None

    def resizeEvent(self, event):
        self.background_label.setGeometry(0, 0, self.width(), self.height())

    def open_lab(self, n):
        if n == 1:
            self.lab1_widget = Lab1Widget(self)
            self.lab1_widget.show()
            self.hide()
        elif n == 2:
            self.lab2_widget = Lab2Widget(self)
            self.lab2_widget.show()
            self.hide()

class Lab1Widget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.setWindowTitle("Лабораторная №1 — Мониторинг батареи")
        self.setGeometry(200, 100, 900, 500)

        self.background_label = QLabel(self)
        self.background_label.setScaledContents(True)
        self.background_label.setPixmap(QtGui.QPixmap("assets/Menu_Theme_Voidheart.webp"))
        self.background_label.setGeometry(0, 0, self.width(), self.height())

        self.overlay = QLabel(self)
        self.overlay.setStyleSheet("background-color: rgba(10, 10, 20, 180);")
        self.overlay.setGeometry(0, 0, self.width(), self.height())

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.setContentsMargins(40, 40, 40, 40)

        title = QLabel("Мониторинг состояния батареи")
        title.setFont(QFont("Century Gothic", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #e9ecef;")

        self.knight_label = QLabel()
        self.knight_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.knight_label.setFixedSize(300, 300)

        self.movie_run = QMovie("assets/knight_run.gif")
        self.movie_rest = QMovie("assets/knight_rest.gif")
        self.movie_run.setScaledSize(QtCore.QSize(300, 300))
        self.movie_rest.setScaledSize(QtCore.QSize(300, 300))
        self.knight_label.setMovie(self.movie_rest)
        self.movie_rest.start()

        self.info_label = QLabel("Загрузка данных...")
        self.info_label.setFont(QFont("Consolas", 12))
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setStyleSheet("color: #74c0fc;")

        btn_layout = QHBoxLayout()
        self.sleep_btn = HollowButton("Режим сна")
        self.hibernate_btn = HollowButton("Гибернация")
        self.sleep_btn.clicked.connect(self.send_sleep)
        self.hibernate_btn.clicked.connect(self.send_hibernate)
        btn_layout.addWidget(self.sleep_btn)
        btn_layout.addWidget(self.hibernate_btn)

        self.back_btn = HollowButton("Назад в меню")
        self.back_btn.clicked.connect(self.return_to_menu)

        self.main_layout.addWidget(title)
        self.main_layout.addSpacing(20)
        self.main_layout.addWidget(self.knight_label, alignment=Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addSpacing(20)
        self.main_layout.addWidget(self.info_label)
        self.main_layout.addSpacing(20)
        self.main_layout.addLayout(btn_layout)
        self.main_layout.addSpacing(20)
        self.main_layout.addWidget(self.back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.process = QProcess(self)
        self.process.setProgram("lab1/stat.exe")
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.start()

        self.timer = QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start()

        self.opacity = 0.3
        self.anim_dir = 1
        self.current_state = "Online"

    def resizeEvent(self, event):
        self.background_label.setGeometry(0, 0, self.width(), self.height())
        self.overlay.setGeometry(0, 0, self.width(), self.height())

    def update_animation(self):
        self.opacity += 0.05 * self.anim_dir
        if self.opacity >= 1 or self.opacity <= 0.3:
            self.anim_dir *= -1
        color = QColor(116, 192, 252)
        self.info_label.setStyleSheet(f"color: rgba({color.red()}, {color.green()}, {color.blue()}, {int(self.opacity*255)});")

    def read_output(self):
        while self.process.canReadLine():
            line = self.process.readLine().data().decode("utf-8").strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                txt = (
                    f"Источник питания: {data['powerSource']}\n"
                    f"Тип батареи: {data['batteryType']}\n"
                    f"Заряд: {data['batteryLevel']}%\n"
                    f"Время работы: {data['batteryLifeTime']} сек\n"
                    f"Полная жизнь: {data['batteryFullLifeTime']} сек"
                )
                self.info_label.setText(txt)

                new_state = data["powerSource"]
                if new_state != self.current_state:
                    self.current_state = new_state
                    if new_state == "Offline":
                        self.knight_label.setMovie(self.movie_run)
                        self.movie_rest.stop()
                        self.movie_run.start()
                    else:
                        self.knight_label.setMovie(self.movie_rest)
                        self.movie_run.stop()
                        self.movie_rest.start()
            except Exception:
                pass

    def send_sleep(self):
        if self.process.state() == QProcess.ProcessState.Running:
            self.process.write(b"sleep\n")

    def send_hibernate(self):
        if self.process.state() == QProcess.ProcessState.Running:
            self.process.write(b"hibernate\n")

    def return_to_menu(self):
        self.process.kill()
        self.parent.show()
        self.close()
        
class Lab2Widget(QWidget):
    """Виджет для Лабораторной работы №2: Отображение данных PCI из файла."""
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.setWindowTitle("Лабораторная №2 — Мониторинг PCI устройств")
        self.setGeometry(200, 100, 1000, 600)

        self.background_label = QLabel(self)
        self.background_label.setScaledContents(True)
        self.background_label.setPixmap(QtGui.QPixmap("assets/Menu_Theme_Voidheart.webp"))
        self.background_label.setGeometry(0, 0, self.width(), self.height())
        self.overlay = QLabel(self)
        self.overlay.setStyleSheet("background-color: rgba(10, 10, 20, 180);")
        self.overlay.setGeometry(0, 0, self.width(), self.height())


        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.setContentsMargins(40, 40, 40, 40)

        title = QLabel("Список PCI устройств")
        title.setFont(QFont("Century Gothic", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #e9ecef;")

        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(6)
        self.table_widget.setHorizontalHeaderLabels([
            "Bus", "Dev", "Func", "VendorID", "DeviceID", "Device Class"
        ])
        self.table_widget.setStyleSheet("""
            QTableWidget {
                background-color: #1d1f25;
                color: white;
                border: 2px solid #4c6ef5;
                gridline-color: #4c6ef5;
            }
            QHeaderView::section {
                background-color: #293040;
                color: #74c0fc;
                padding: 4px;
                border: 1px solid #4c6ef5;
            }
            QTableWidget::item {
                 padding: 5px;
            }
        """)
        self.table_widget.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.table_widget.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.info_label = QLabel("Загрузка данных PCI...")
        self.info_label.setFont(QFont("Consolas", 12))
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setStyleSheet("color: #74c0fc;")
        self.info_label.setMaximumHeight(20)


        self.back_btn = HollowButton("Назад в меню")
        self.back_btn.clicked.connect(self.return_to_menu)

        self.main_layout.addWidget(title)
        self.main_layout.addSpacing(20)
        self.main_layout.addWidget(self.info_label)
        self.main_layout.addWidget(self.table_widget)
        self.main_layout.addSpacing(20)
        self.main_layout.addWidget(self.back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.process = QProcess(self)
        self.process.setProgram("lab2/pci_scanner.exe")
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.finished.connect(self.process_finished)
        self.process.start()

    def resizeEvent(self, event):
        self.background_label.setGeometry(0, 0, self.width(), self.height())
        self.overlay.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(event)

    def read_output(self):
        self.info_label.setText("Данные загружаются...")
        while self.process.canReadLine():
            line = self.process.readLine().data().decode("utf-8").strip()
            
            if not line: 
                continue

            data_fields = line.split()

            if data_fields and data_fields[0] == "Bus":
                continue
            
            if len(data_fields) == 6:
                row_count = self.table_widget.rowCount()
                self.table_widget.setRowCount(row_count + 1)

                for col, text in enumerate(data_fields):
                    item = QTableWidgetItem(text)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.table_widget.setItem(row_count, col, item)


    def process_finished(self, exitCode, exitStatus):
        if exitStatus == QProcess.ExitStatus.NormalExit and exitCode == 0:
            actual_row_count = self.table_widget.rowCount()
            self.info_label.setText(f"Загрузка завершена. Найдено {actual_row_count} устройств.")
        else:
            error_message = self.process.readAllStandardError().data().decode("utf-8").strip()
            if not error_message:
                 error_message = f"Процесс завершился с ошибкой: {exitCode}."

            self.info_label.setText(f"Ошибка загрузки: {error_message}. Убедитесь, что 'lab2/pci_scanner.exe' существует и 'C:\\winxp\\pci_list.txt' доступен.")
            self.table_widget.clearContents()
            self.table_widget.setRowCount(0)

    def return_to_menu(self):
        self.process.kill()
        self.parent.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    app.setStyleSheet("""
        QWidget {
            background-color: #1d1f25;
            color: #e9ecef;
        }
    """)

    menu = LabSelector()
    menu.show()
    sys.exit(app.exec())
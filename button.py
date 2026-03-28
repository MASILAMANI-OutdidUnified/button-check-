from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QMenu
from PyQt6.QtGui import QIcon, QFont, QPixmap, QMovie
from PyQt6.QtCore import QSize

import sys

class Window(QWidget):
    def __init__(self):
        super().__init__()

        self.setGeometry(200,200,700, 400)
        self.setWindowTitle("PyQt PushButton")
        self.setWindowIcon(QIcon('images/pythonn.png'))

        self.create_button()


    def create_button(self):
        btn = QPushButton("Click", self)
        btn.setGeometry(10,10,100,50)
        btn.setFont(QFont("Times",14, QFont.Weight.ExtraBold))
        btn.setIcon(QIcon("images/pythonn.png"))
        btn.setIconSize(QSize(36,36))

        #popup menu

        menu = QMenu()
        menu.setFont(QFont("Times",14, QFont.Weight.ExtraBold))
        menu.setStyleSheet('background-color:orange')
        menu.addAction("Copy")
        menu.addAction("Cut")
        menu.addAction("Paste")
        btn.setMenu(menu)




app = QApplication(sys.argv)
window = Window()
window.show()
sys.exit(app.exec())


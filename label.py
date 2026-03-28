from PyQt6.QtWidgets import QApplication, QWidget, QLabel
from PyQt6.QtGui import QIcon, QFont, QPixmap, QMovie

import sys
class Window(QWidget):
    def __init__(self):
        super().__init__()

        self.setGeometry(200,200,700,400 )
        self.setWindowTitle("Python GUI Development")
        self.setWindowIcon(QIcon('images/python.png'))

        '''
        label = QLabel("Python QUI Label",self)
        label.setText("New Text is Here")
        label.move(100,100)
        label.setFont(QFont("Bodoni MT Black",15))
        label.setStyleSheet('color:blue')

        label.setText(str(12))
        label.setNum(15)
        label.setText("Hello World")
        label.clear()
        '''

        '''
        label = QLabel(self)
        pixmap = QPixmap('images/python.png')
        label.setPixmap(pixmap)
        '''
        label = QLabel(self)
        movie = QMovie('images/heart.gif')
        movie.setSpeed(500)
        label.setMovie(movie)
        movie.start()




app = QApplication(sys.argv)
window = Window()
window.show()
sys.exit(app.exec())
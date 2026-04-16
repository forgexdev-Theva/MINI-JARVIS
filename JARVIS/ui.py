from PyQt5.QtWidgets import QLabel, QWidget, QVBoxLayout
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class JarvisUI(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("JARVIS")
        self.setGeometry(200, 100, 700, 500)
        self.setStyleSheet("background-color: black;")

        layout = QVBoxLayout()

        self.title = QLabel("JARVIS")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Arial", 32))
        self.title.setStyleSheet("color: cyan;")

        self.status = QLabel("Status: Waiting...")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("color: white; font-size: 18px;")

        self.output = QLabel("System Ready 👋")
        self.output.setAlignment(Qt.AlignCenter)
        self.output.setWordWrap(True)
        self.output.setStyleSheet("color: cyan; font-size: 18px;")

        layout.addWidget(self.title)
        layout.addWidget(self.status)
        layout.addWidget(self.output)

        self.setLayout(layout)

    def update_status(self, text):
        self.status.setText(text)

    def update_output(self, text):
        self.output.setText(text)
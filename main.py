# main.py
import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QMessageBox, QCheckBox
)
from PyQt6.QtCore import Qt

from auth import create_master_password, verify_master_password, MASTER_FILE
from database import init_db, load_or_create_vault_key
from ui.dashboard_ui import DashboardWindow


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔐 SecureVault Login")
        self.setGeometry(600, 300, 360, 230)
        self.setStyleSheet("background-color: #121212; color: #EEE; font-family: 'Segoe UI';")

        self.title_label = QLabel("Enter Master Password:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Master password")

        self.show_chk = QCheckBox("Show")
        self.show_chk.stateChanged.connect(self.toggle_show)

        self.unlock_btn = QPushButton("Unlock")
        self.unlock_btn.clicked.connect(self.check_password)

        layout = QVBoxLayout()
        inner = QHBoxLayout()
        inner.addWidget(self.password_input)
        inner.addWidget(self.show_chk)
        layout.addWidget(self.title_label)
        layout.addLayout(inner)
        layout.addWidget(self.unlock_btn)
        self.setLayout(layout)

        if not os.path.exists(MASTER_FILE):
            self.title_label.setText("Create Master Password:")

    def toggle_show(self, state):
        self.password_input.setEchoMode(QLineEdit.EchoMode.Normal if state else QLineEdit.EchoMode.Password)

    def check_password(self):
        password = self.password_input.text().strip()
        if not password:
            QMessageBox.warning(self, "Empty", "Please enter a password.")
            return

        # First-time setup
        if not os.path.exists(MASTER_FILE):
            create_master_password(password)
            QMessageBox.information(self, "Created", "Master password created! Restart app.")
            return

        # Normal login
        if verify_master_password(password):
            init_db()
            try:
                key = load_or_create_vault_key(password)
            except ValueError:
                QMessageBox.critical(self, "Access Denied", "Unable to decrypt vault key. Wrong master password.")
                return

            QMessageBox.information(self, "Access Granted", "Welcome to SecureVault!")
            self.close()
            self.vault = DashboardWindow(key)
            self.vault.show()
        else:
            QMessageBox.warning(self, "Access Denied", "Incorrect master password or device mismatch.")


if __name__ == "__main__":
    if not os.path.exists("data"):
        os.makedirs("data", exist_ok=True)

    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())
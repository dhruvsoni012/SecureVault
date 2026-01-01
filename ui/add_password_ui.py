 
# ui/add_password_ui.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QMessageBox
from database import add_password
from utils import generate_password
import sqlite3
from database import DB_PATH, encrypt_password

class AddPasswordWindow(QWidget):
    def __init__(self, key, parent=None):
        super().__init__()
        self.key = key
        self.parent_window = parent
        self.setWindowTitle("Add New Password")
        self.setGeometry(650, 300, 350, 400)
        self.setStyleSheet("""
            QWidget { background-color: #121212; color: #EEE; font-family: 'Segoe UI'; }
            QLineEdit { border: 1px solid #333; border-radius: 6px; padding: 6px; background-color: #1E1E1E; }
            QPushButton { background-color: #3B3B3B; border-radius: 6px; padding: 8px; color: #EEE; }
            QPushButton:hover { background-color: #505050; }
        """)

        layout = QVBoxLayout()
        self.platform = QLineEdit()
        self.platform.setPlaceholderText("Platform (Required)")
        self.username = QLineEdit()
        self.username.setPlaceholderText("Username (Required)")
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password (Required)")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.email = QLineEdit()
        self.email.setPlaceholderText("Email (Optional)")
        self.mobile = QLineEdit()
        self.mobile.setPlaceholderText("Mobile (Optional)")

        self.gen_btn = QPushButton("Generate Strong Password")
        self.gen_btn.clicked.connect(self.generate_strong_password)

        self.save_btn = QPushButton("Save Securely")
        self.save_btn.clicked.connect(self.save_data)

        for w in [self.platform, self.username, self.password, self.email, self.mobile, self.gen_btn, self.save_btn]:
            layout.addWidget(w)
        self.setLayout(layout)

    def generate_strong_password(self):
        pwd = generate_password(16, True)
        self.password.setText(pwd)
        self.password.setEchoMode(QLineEdit.EchoMode.Normal)

    def save_data(self):
        p = self.platform.text().strip()
        u = self.username.text().strip()
        pwd = self.password.text().strip()
        e = self.email.text().strip()
        m = self.mobile.text().strip()
        
        if not p or not u or not pwd:
            QMessageBox.warning(self, "Missing Fields", "Platform, Username, and Password are required!")
            return
        if not e and not m:
            QMessageBox.warning(self, "Validation", "At least one of Email or Mobile must be filled!")
            return
        
        add_password(p, u, pwd, self.key, e or None, m or None)
        QMessageBox.information(self, "Saved", f"Password stored securely!\n\n🔐 Your password is:\n{pwd}")
        
        if self.parent_window:
            self.parent_window.load_data()
        
        self.close()


class EditPasswordWindow(QWidget):
    def __init__(self, key, record, parent=None):
        super().__init__()
        self.key = key
        self.record_id = record["id"]
        self.parent_window = parent

        self.setWindowTitle("Edit Password")
        self.setGeometry(650, 300, 350, 400)
        self.setStyleSheet("""
            QWidget { background-color: #121212; color: #EEE; font-family: 'Segoe UI'; }
            QLineEdit { border: 1px solid #333; border-radius: 6px; padding: 6px; background-color: #1E1E1E; }
            QPushButton { background-color: #3B3B3B; border-radius: 6px; padding: 8px; color: #EEE; }
            QPushButton:hover { background-color: #505050; }
        """)

        layout = QVBoxLayout()
        
        self.platform = QLineEdit(record["platform"])
        self.username = QLineEdit(record["username"])
        self.email = QLineEdit(record["email"] or "")
        self.mobile = QLineEdit(record["mobile"] or "")
        self.password = QLineEdit(record["password"])
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        self.update_btn = QPushButton("Update Entry")
        self.update_btn.clicked.connect(self.update_data)

        for w in [self.platform, self.username, self.email, self.mobile, self.password, self.update_btn]:
            layout.addWidget(w)
        
        self.setLayout(layout)

    def update_data(self):
        p = self.platform.text().strip()
        u = self.username.text().strip()
        pwd = self.password.text().strip()
        e = self.email.text().strip()
        m = self.mobile.text().strip()

        if not p or not u or not pwd:
            QMessageBox.warning(self, "Missing", "Platform, Username and Password are required.")
            return

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        enc_pwd = encrypt_password(pwd, self.key)
        cur.execute(
            "UPDATE passwords SET platform=?, username=?, email=?, mobile=?, password=? WHERE id=?",
            (p, u, e, m, enc_pwd, self.record_id)
        )
        conn.commit()
        conn.close()

        QMessageBox.information(self, "Updated", "Password updated successfully.")
        
        if self.parent_window:
            self.parent_window.load_data()
        
        self.close()
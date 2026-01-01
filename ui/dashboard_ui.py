 
# ui/dashboard_ui.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QMessageBox, QApplication, QHeaderView, QLineEdit
)
from PyQt6.QtCore import Qt, QTimer
from database import fetch_passwords, delete_password, get_stats
from ui.add_password_ui import AddPasswordWindow, EditPasswordWindow
import pyperclip
import os
import sys

AUTO_LOCK_TIME = 5 * 60 * 1000  # 5 minutes


class DashboardWindow(QWidget):
    def __init__(self, key):
        super().__init__()
        self.key = key
        self.setWindowTitle("SecureVault Dashboard 🔐")
        self.setGeometry(450, 200, 900, 500)
        self.setStyleSheet("""
            QWidget { background-color: #121212; color: #EEE; font-family: 'Segoe UI'; }
            QTableWidget { background-color: #1E1E1E; border: none; gridline-color: #333; color: #EEE; }
            QHeaderView::section { background-color: #2E2E2E; color: #EEE; }
            QPushButton { background-color: #3B3B3B; border-radius: 6px; padding: 6px; }
            QPushButton:hover { background-color: #505050; }
            QLineEdit { background-color: #1E1E1E; border: 1px solid #333; padding: 6px; color: #EEE; }
        """)

        layout = QVBoxLayout()
        header = QHBoxLayout()
        title = QLabel("🔐 Your Encrypted Passwords")

        self.add_btn = QPushButton("➕ Add")
        self.add_btn.clicked.connect(self.open_add_password)

        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.clicked.connect(self.load_data)

        self.lock_btn = QPushButton("🔒 Lock")
        self.lock_btn.clicked.connect(self.lock_app)

        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search...")
        self.search_input.textChanged.connect(self.on_search)

        header.addWidget(title)
        header.addWidget(self.search_input)
        header.addStretch()
        for b in [self.add_btn, self.refresh_btn, self.lock_btn]:
            header.addWidget(b)
        layout.addLayout(header)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Platform", "Username", "Email", "Mobile", "Password", "Actions"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_data()
        self.setup_autolock()

    def on_search(self):
        query = self.search_input.text().strip()
        self.load_data(query if query else None)

    def load_data(self, search_query=None):
        self.table.setRowCount(0)
        try:
            data = fetch_passwords(self.key, search_query)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Decryption failed: {e}")
            return

        for row, record in enumerate(data):
            self.table.insertRow(row)

            for i, f in enumerate(["id", "platform", "username", "email", "mobile"]):
                item = QTableWidgetItem(str(record[f] or "-"))
                item.setFlags(item.flags() ^ Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row, i, item)

            hidden = QTableWidgetItem("••••••••")
            hidden.setData(Qt.ItemDataRole.UserRole, record["password"])
            hidden.setFlags(hidden.flags() ^ Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, 5, hidden)

            # Actions
            show_btn = QPushButton("👁")
            copy_btn = QPushButton("📋")
            edit_btn = QPushButton("✏")
            delete_btn = QPushButton("🗑")

            show_btn.clicked.connect(lambda _, r=row: self.toggle_password(r))
            copy_btn.clicked.connect(lambda _, r=row: self.copy_password(r))
            edit_btn.clicked.connect(lambda _, r=row: self.edit_password(r))
            delete_btn.clicked.connect(lambda _, r=row: self.delete_entry(r))

            action_widget = QWidget()
            hl = QHBoxLayout(action_widget)
            hl.addWidget(show_btn)
            hl.addWidget(copy_btn)
            hl.addWidget(edit_btn)
            hl.addWidget(delete_btn)
            hl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            hl.setContentsMargins(0, 0, 0, 0)
            self.table.setCellWidget(row, 6, action_widget)

    def toggle_password(self, row):
        item = self.table.item(row, 5)
        if item.text() == "••••••••":
            item.setText(item.data(Qt.ItemDataRole.UserRole))
        else:
            item.setText("••••••••")

    def copy_password(self, row):
        pwd = self.table.item(row, 5).data(Qt.ItemDataRole.UserRole)
        pyperclip.copy(pwd)
        QMessageBox.information(self, "Copied", "Password copied to clipboard!")

    def edit_password(self, row):
        record = {
            "id": int(self.table.item(row, 0).text()),
            "platform": self.table.item(row, 1).text(),
            "username": self.table.item(row, 2).text(),
            "email": self.table.item(row, 3).text() if self.table.item(row, 3).text() != "-" else "",
            "mobile": self.table.item(row, 4).text() if self.table.item(row, 4).text() != "-" else "",
            "password": self.table.item(row, 5).data(Qt.ItemDataRole.UserRole)
        }
        self.edit_window = EditPasswordWindow(self.key, record, self)
        self.edit_window.show()

    def delete_entry(self, row):
        platform = self.table.item(row, 1).text()
        record_id = int(self.table.item(row, 0).text())
        
        reply = QMessageBox.question(
            self, "Confirm", f"Delete password for {platform}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            delete_password(record_id)
            self.load_data()

    def open_add_password(self):
        self.add_window = AddPasswordWindow(self.key, self)
        self.add_window.show()

    def setup_autolock(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.lock_app)
        self.timer.start(AUTO_LOCK_TIME)
        self.installEventFilter(self)

    def eventFilter(self, obj, event):
        self.timer.start(AUTO_LOCK_TIME)
        return super().eventFilter(obj, event)

    def lock_app(self):
        QMessageBox.information(self, "Locked", "Vault locked due to inactivity.")
        QApplication.quit()
        os.system(f"python {sys.argv[0]}")
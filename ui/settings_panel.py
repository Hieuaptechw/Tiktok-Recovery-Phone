from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTextEdit, QLineEdit,
    QCheckBox, QHBoxLayout, QPushButton
)
from PyQt6.QtCore import Qt


class SettingsPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("settings-panel")
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Section header
        section_header = QLabel("⚙️ Settings")
        section_header.setObjectName("section-title")
        layout.addWidget(section_header)
        
        # Profile IDs
        profile_label = QLabel("Profile IDs")
        profile_label.setObjectName("form-label")
        layout.addWidget(profile_label)

        self.profile_textarea = QTextEdit()
        self.profile_textarea.setPlaceholderText("Enter each profile_id on a new line...")
        self.profile_textarea.setMaximumHeight(120)
        layout.addWidget(self.profile_textarea)
        
        # Password
        password_label = QLabel("Password")
        password_label.setObjectName("form-label")
        layout.addWidget(password_label)

        pass_layout = QHBoxLayout()
        self.password_field = QLineEdit()
        self.password_field.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_field.setText("Hieu20051eee@")

        # 👁 nút show/hide password
        self.toggle_btn = QPushButton("👁")
        self.toggle_btn.setCheckable(True)
        self.toggle_btn.setFixedWidth(40)
        self.toggle_btn.clicked.connect(self.toggle_password)

        pass_layout.addWidget(self.password_field)
        pass_layout.addWidget(self.toggle_btn)

        layout.addLayout(pass_layout)
        
        # Checkboxes
        checkbox_widget = QWidget()
        checkbox_layout = QHBoxLayout(checkbox_widget)
        checkbox_layout.setContentsMargins(0, 10, 0, 0)
        
        self.cb_remember = QCheckBox("Remember me")
        self.cb_autologin = QCheckBox("Auto login")
        checkbox_layout.addWidget(self.cb_remember)
        checkbox_layout.addWidget(self.cb_autologin)

        layout.addWidget(checkbox_widget)
        layout.addStretch()

    def toggle_password(self):
        if self.toggle_btn.isChecked():
            self.password_field.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_btn.setText("🙈")
        else:
            self.password_field.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_btn.setText("👁")


    def get_profile_ids(self):
        text = self.profile_textarea.toPlainText()
        profiles = [line.strip() for line in text.splitlines() if line.strip()]
        return profiles

    # 👉 Lấy password
    def get_password(self):
        return self.password_field.text().strip()

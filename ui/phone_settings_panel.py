import json
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QPushButton, QLineEdit

from PyQt6.QtWidgets import QMessageBox

class PhoneSettingsPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("phone-panel")
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Section header
        section_header = QLabel("📱 Phone Settings")
        section_header.setObjectName("section-title")
        layout.addWidget(section_header)

        with open("sites.json", "r", encoding="utf-8") as f:
            self.sites_data = json.load(f)["sites"]

        site_label = QLabel("Phone Site")
        site_label.setObjectName("form-label")
        layout.addWidget(site_label)

        self.site_combo = QComboBox()
        for site in self.sites_data:
            self.site_combo.addItem(site["name"], site)
        self.site_combo.currentIndexChanged.connect(self.update_carriers)
        layout.addWidget(self.site_combo)

        
        token_label = QLabel("API Token")
        token_label.setObjectName("form-label")
        layout.addWidget(token_label)

        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("Enter your API token here...")
        layout.addWidget(self.token_input)

       
        network_label = QLabel("Network")
        network_label.setObjectName("form-label")
        layout.addWidget(network_label)

        self.network_combo = QComboBox()
        layout.addWidget(self.network_combo)

        balance_btn = QPushButton("♻️ Check Balance")
        balance_btn.setObjectName("btnn-secondary")
        balance_btn.clicked.connect(self.check_balance)
        layout.addWidget(balance_btn)

        layout.addStretch()

       
        self.update_carriers(0)

    def update_carriers(self, index):
        """Update carriers khi chọn site"""
        self.network_combo.clear()
        carriers = self.sites_data[index]["carriers"]

        for carrier in carriers:
            self.network_combo.addItem(carrier["name"], carrier["id"])

        
        self.network_combo.addItem("Random", "random")

        self.network_combo.addItem("Custom option", "custom")

    def get_selected_site(self):
        return self.site_combo.currentData()

    def get_selected_carrier(self):
        return {
            "name": self.network_combo.currentText(),
            "id": self.network_combo.currentData()
        }

    def get_token(self):
        return self.token_input.text().strip()
    def check_balance(self):
        try:
            site = self.get_selected_site()
            token = self.get_token()
            carrier = self.get_selected_carrier()

            if not site or not token:          
                self.show_warning("Thiếu dữ liệu", "⚠️ Chưa chọn site hoặc chưa nhập token")
                return


            print(f"Đang check balance cho site {site['name']}...")

            # Ví dụ gọi API
            if site["name"] == "365OTP":
                from core.phone_api import Otp365
                api = Otp365(
                    api_key=token, 
                    base_url=site["base_url"], 
                    service_id=site["service_id"], 
                    carriers=[carrier["id"]]
                )
                balance = api.check_balance()  
                print(f"Balance: {balance}")
            elif site["name"] == "CHAYCODESO3":
                from core.phone_api import Chaycodeso3
                api = Chaycodeso3(
                    api_key=token, 
                    base_url=site["base_url"], 
                    service_id=site["service_id"], 
                    carriers=[carrier["id"]]
                )
                balance = api.check_balance()
                print(f"Balance: {balance}")
            elif site["name"] == "VIOTP":
                from core.phone_api import Viotp
                api = Viotp(
                    api_key=token, 
                    base_url=site["base_url"], 
                    service_id=site["service_id"], 
                    carriers=[carrier["id"]]
                )
                balance = api.check_balance()
                print(f"Balance: {balance}")
            if balance is not None:
                self.show_warning("Balance", f"💰 Balance của bạn: {balance}")
            else:
                self.show_warning("Lỗi", "⚠️ Không lấy được balance")
        except Exception as e:
            self.show_warning("Lỗi", f"⚠️ Lỗi khi check balance: {e}")

    def show_warning(self, title, message):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)

        # 🎨 CSS cho QMessageBox
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: #2b2b2b;
                color: #ffffff;
                font-size: 14px;
                font-family: "Segoe UI";
            }
            QMessageBox QLabel {
                color: #f0f0f0;
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #0078d7;
                color: white;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 13px;
                font-weight: bold;
            }
            QMessageBox QPushButton:hover {
                background-color: #005a9e;
            }
            QMessageBox QPushButton:pressed {
                background-color: #003f6b;
            }
        """)
        msg_box.exec()
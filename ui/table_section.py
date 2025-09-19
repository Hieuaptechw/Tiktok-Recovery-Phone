from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtGui import QColor


class TableSection(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # 🔹 Section Header
        section_header = QLabel("📊 Account List")
        section_header.setObjectName("section-title")
        layout.addWidget(section_header)

        # 🔹 Tạo bảng
        self.table = QTableWidget()
        self.setup_table()
        layout.addWidget(self.table)

    def setup_table(self):
        headers = [
            "#", "Name", "UID", "Password", "Phone" ,
            "Follower", "Following", "Like", "Xu", "IP"
        ]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)

        # ❌ Ẩn cột bên trái (vertical header)
        self.table.verticalHeader().setVisible(False)

        # 🔹 Load sample data
        sample_data = [
            
        ]
        self.load_data(sample_data)

        # 🔹 Tự động co giãn cột
        header = self.table.horizontalHeader()
        for i in range(len(headers)):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)

    def load_data(self, data):
        """Nạp dữ liệu vào bảng"""
        self.table.setRowCount(len(data))
        for row, row_data in enumerate(data):
            for col, value in enumerate(row_data):
                item = QTableWidgetItem(value)

                # 🔹 Tô màu cho cột Status (cột cuối)
                if col == self.table.columnCount() - 1:
                    if value.lower() == "active":
                        item.setBackground(QColor(76, 175, 80))  # xanh lá
                    else:
                        item.setBackground(QColor(244, 67, 54))  # đỏ
                    item.setForeground(QColor(255, 255, 255))

                self.table.setItem(row, col, item)
    def append_row(self, row_data):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for col, value in enumerate(row_data):
            item = QTableWidgetItem(str(value))
            self.table.setItem(row, col, item)

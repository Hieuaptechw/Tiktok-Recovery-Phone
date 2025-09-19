from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import pyqtSignal

class ActionsPanel(QWidget):
    # Tạo signal
    start_clicked = pyqtSignal()
    stop_clicked = pyqtSignal()
    open_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setObjectName("actions-panel")
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Section header
        section_header = QLabel("▶️ Actions")
        section_header.setObjectName("section-title")
        layout.addWidget(section_header)
        
        # Action buttons
        button_widget = QWidget()
        button_layout = QHBoxLayout(button_widget)
        button_layout.setSpacing(10)
        
        open_btn = QPushButton("📂 Open Folder")
        open_btn.setObjectName("btn-secondary")
        stop_btn = QPushButton("⏹️ Stop")
        stop_btn.setObjectName("btn-danger")
        start_btn = QPushButton("▶️ Start")
        start_btn.setObjectName("btn-success")
        
        # Kết nối signal
        open_btn.clicked.connect(self.open_clicked.emit)
        stop_btn.clicked.connect(self.stop_clicked.emit)
        start_btn.clicked.connect(self.start_clicked.emit)
        
        button_layout.addWidget(open_btn)
        button_layout.addWidget(stop_btn)
        button_layout.addWidget(start_btn)
        
        layout.addWidget(button_widget)
        
        # Status
        status_widget = QWidget()
        status_widget.setObjectName("status-panel")
        status_layout = QHBoxLayout(status_widget)
        status_layout.setContentsMargins(15, 8, 15, 8)
        
        self.status_indicator = QLabel()
        self.status_indicator.setFixedSize(12, 12)
        self.status_indicator.setObjectName("status-indicator")
        self.status_text = QLabel("Idle")
        
        status_layout.addWidget(self.status_indicator)
        status_layout.addWidget(self.status_text)
        status_layout.addStretch()
        
        layout.addWidget(status_widget)
        layout.addStretch()

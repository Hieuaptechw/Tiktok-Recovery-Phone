from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from pathlib import Path

class HeaderWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 10)
        
        # Logo
        logo_widget = QWidget()
        logo_layout = QHBoxLayout(logo_widget)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        
        # Load image logo if available, else fallback to emoji
        logo_icon = QLabel()
        project_root = Path(__file__).resolve().parent.parent
        logo_path = project_root / "tik-tok.png"
        if logo_path.exists():
            pixmap = QPixmap(str(logo_path))
            if not pixmap.isNull():
                pixmap = pixmap.scaled(30, 30, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                logo_icon.setPixmap(pixmap)
            else:
                logo_icon.setText("📱")
        else:
            logo_icon.setText("📱")
        logo_icon.setObjectName("logo-icon")
        logo_text = QLabel("TIKTOK HIEUSOFT")
        logo_text.setObjectName("logo-text")
        
        logo_layout.addWidget(logo_icon)
        logo_layout.addWidget(logo_text)
        logo_layout.addStretch()
        
        # Stats
        stats_widget = QWidget()
        stats_layout = QHBoxLayout(stats_widget)
        stats_layout.setSpacing(20)
        
        # ✅ Lưu QLabel vào self để update sau
        self.total_label = QLabel("0")
        self.success_label = QLabel("0")
        self.fail_label = QLabel("0")

        stats_layout.addWidget(self.create_stat_widget(self.total_label, "Total", "stat-total"))
        stats_layout.addWidget(self.create_stat_widget(self.success_label, "Success", "stat-success"))
        stats_layout.addWidget(self.create_stat_widget(self.fail_label, "Fail", "stat-fail"))
        
        layout.addWidget(logo_widget)
        layout.addStretch()
        layout.addWidget(stats_widget)
    
    def create_stat_widget(self, value_label, label, object_name):
        widget = QWidget()
        widget.setObjectName(object_name)
        layout = QHBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(15, 8, 15, 8)
        
        value_label.setObjectName("stat-value")
        label_label = QLabel(label)
        label_label.setObjectName("stat-label")
        
        layout.addWidget(value_label)
        layout.addWidget(label_label)
        
        return widget

    def update_stats(self, total, success, fail):
        """Cập nhật giao diện thống kê"""
        self.total_label.setText(str(total))
        self.success_label.setText(str(success))
        self.fail_label.setText(str(fail))

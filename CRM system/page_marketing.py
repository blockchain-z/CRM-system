# page_marketing.py
import sqlite3
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
                             QComboBox, QPushButton, QListWidget, QListWidgetItem, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class MarketingPage(QWidget):
    def __init__(self, data_manager):
        super().__init__()
        self.data_manager = data_manager
        self.init_ui()
        
    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)
        
        # 標題
        title = QLabel("精準行銷與目標客群推播 (Marketing Campaign)")
        title.setFont(QFont("Microsoft JhengHei", 16, QFont.Weight.Bold))
        main_layout.addWidget(title)
        
        # 上半部：條件篩選器
        filter_frame = QFrame()
        filter_frame.setStyleSheet("background-color: #1C1E22; border-radius: 8px; border: 1px solid #2C3136;")
        filter_layout = QHBoxLayout()
        filter_layout.setContentsMargins(15, 12, 15, 12)
        
        lbl_filter = QLabel("🎯 選擇目標行銷客群:")
        lbl_filter.setStyleSheet("color: #00D2FF; font-weight: bold; font-size: 14px;")
        
        self.combo_target_level = QComboBox()
        self.combo_target_level.addItems(["核心 VIP 客戶", "重要深耕客戶", "一般價值客戶", "潛在機會客戶"])
        self.combo_target_level.setStyleSheet("background-color: #131517; color: white; padding: 6px; border-radius: 4px; border: 1px solid #23272A;")
        
        btn_filter = QPushButton("過濾受眾名單")
        btn_filter.setStyleSheet("background-color: #1A2B35; color: #00D2FF; border: 1px solid #00D2FF; padding: 6px 15px; font-weight: bold; border-radius: 4px;")
        btn_filter.clicked.connect(self.filter_marketing_audience)
        
        filter_layout.addWidget(lbl_filter)
        filter_layout.addWidget(self.combo_target_level, stretch=1)
        filter_layout.addWidget(btn_filter)
        filter_frame.setLayout(filter_layout)
        main_layout.addWidget(filter_frame)
        
        # 下半部：受眾名單與導出
        list_frame = QFrame()
        list_frame.setStyleSheet("background-color: #1C1E22; border-radius: 12px; border: 1px solid #23272A;")
        list_layout = QVBoxLayout()
        list_layout.setContentsMargins(15, 15, 15, 15)
        
        list_title_layout = QHBoxLayout()
        list_title = QLabel("📄 預計推播受眾清單")
        list_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        
        self.lbl_count = QLabel("受眾總數: 0 人")
        self.lbl_count.setStyleSheet("color: #8A929A;")
        
        list_title_layout.addWidget(list_title)
        list_title_layout.addStretch()
        list_title_layout.addWidget(self.lbl_count)
        list_layout.addLayout(list_title_layout)
        
        # 顯示名單的 ListWidget
        self.audience_list_widget = QListWidget()
        self.audience_list_widget.setStyleSheet("""
            QListWidget { background-color: #131517; border: 1px solid #2C3136; border-radius: 6px; color: white; padding: 5px; }
            QListWidget::item { border-bottom: 1px solid #1C1E22; padding: 8px; color: #FFF; }
            QListWidget::item:hover { background-color: #1C1E22; color: #00FF87; }
        """)
        list_layout.addWidget(self.audience_list_widget)
        
        # 行銷發送按鈕
        self.btn_export = QPushButton("⚡ 生成 EDM 行銷發送任務檔案")
        self.btn_export.setStyleSheet("background-color: #162E26; color: #00FF87; border: 1px solid #00FF87; padding: 12px; font-weight: bold; font-size: 14px; border-radius: 6px;")
        self.btn_export.clicked.connect(self.export_campaign_list)
        self.btn_export.setEnabled(False) # 預設沒名單不給按
        list_layout.addWidget(self.btn_export)
        
        list_frame.setLayout(list_layout)
        main_layout.addWidget(list_frame)
        self.setLayout(main_layout)

    def filter_marketing_audience(self):
        """核心邏輯：從 SQLite 資料庫中動態篩選對應等級的客戶聯絡方式"""
        target_level = self.combo_target_level.currentText()
        self.audience_list_widget.clear()
        
        conn = sqlite3.connect(self.data_manager.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name, email, phone, company FROM customers WHERE level = ?", (target_level,))
        rows = cursor.fetchall()
        conn.close()
        
        self.lbl_count.setText(f"受眾總數: {len(rows)} 人")
        
        if len(rows) == 0:
            item = QListWidgetItem("⚠️ 資料庫中尚無此分群之客戶資料，請先前往『客戶』分頁新增。")
            item.setForeground(Qt.GlobalColor.gray)
            self.audience_list_widget.addItem(item)
            self.btn_export.setEnabled(False)
            return
            
        for row in rows:
            name, email, phone, company = row
            email_display = email if email else "[未填 Email]"
            phone_display = phone if phone else "[未填電話]"
            company_display = f"({company})" if company else ""
            
            display_text = f"👤 {name} {company_display}  |  ✉️ {email_display}  |  📱 {phone_display}"
            self.audience_list_widget.addItem(QListWidgetItem(display_text))
            
        self.btn_export.setEnabled(True)

    def export_campaign_list(self):
        """模擬導出行銷活動清單"""
        target_level = self.combo_target_level.currentText()
        QMessageBox.information(
            self, "推播名單導出", 
            f"✅ 系統成功將「{target_level}」行銷推播任務生成！\n已將受眾對接至 EDM 電子郵件自動群發管線。"
        )
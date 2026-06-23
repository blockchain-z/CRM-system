# page_reports.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTextEdit, QPushButton, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import os

class ReportsPage(QWidget):
    def __init__(self, data_manager):
        super().__init__()
        self.data_manager = data_manager
        self.init_ui()
        self.refresh_report() # 初始整理
        
    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)
        
        # 標題
        title = QLabel("顧客多維度核心整合報表（Data Integration）")
        title.setFont(QFont("Microsoft JhengHei", 16, QFont.Weight.Bold))
        main_layout.addWidget(title)
        
        # 說明提示
        tip_lbl = QLabel("💡 說明：此報表自動整合「身份基本資料」與「實質訂單交易行為」等 5 大核心維度數據。")
        tip_lbl.setStyleSheet("color: #8A929A; font-family: 'Microsoft JhengHei';")
        main_layout.addWidget(tip_lbl)
        
        # 報表內容顯示看板
        self.report_display = QTextEdit()
        self.report_display.setReadOnly(True)
        self.report_display.setStyleSheet("""
            QTextEdit {
                background-color: #1C1E22;
                border: 1px solid #2C3136;
                border-radius: 8px;
                color: #00FF87;
                font-family: "Consolas", "Microsoft JhengHei";
                font-size: 14px;
                padding: 15px;
                line-height: 1.5;
            }
        """)
        main_layout.addWidget(self.report_display)
        
        # 實體導出檔案按鈕
        btn_export_file = QPushButton("💾 導出顧客核心維度分析任務報告 (.txt)")
        btn_export_file.setStyleSheet("""
            QPushButton {
                background-color: #162E26; color: #00FF87; border: 1px solid #00FF87; 
                padding: 12px; font-weight: bold; font-size: 14px; border-radius: 6px;
                font-family: 'Microsoft JhengHei';
            }
            QPushButton:hover { background-color: #00FF87; color: #131517; }
        """)
        btn_export_file.clicked.connect(self.export_report_to_file)
        main_layout.addWidget(btn_export_file)

    def refresh_report(self):
        """核心關鍵：向全新雙表大腦調用最新跨表統計資訊，更新 UI 面板文字"""
        if hasattr(self.data_manager, 'generate_report_summary'):
            report_text = self.data_manager.generate_report_summary()
            self.report_display.setPlainText(report_text)

    def export_report_to_file(self):
        """實體導出功能：在本地端直接寫入實體文字報告檔"""
        report_text = self.data_manager.generate_report_summary()
        file_name = "CRM_Core_Report.txt"
        
        try:
            with open(file_name, "w", encoding="utf-8") as f:
                f.write(report_text)
            QMessageBox.information(
                self, "導出成功", 
                f"✅ 多維度整合報表已成功導出！\n實體檔案已儲存至:\n{os.path.abspath(file_name)}"
            )
        except Exception as e:
            QMessageBox.critical(self, "導出失敗", f"寫入實體檔案時發生非預期錯誤: {str(e)}")
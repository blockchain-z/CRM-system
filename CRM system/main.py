import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                             QVBoxLayout, QPushButton, QLabel, QStackedWidget, 
                             QFrame, QLineEdit, QButtonGroup, QListWidget, 
                             QListWidgetItem, QComboBox, QMessageBox)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon, QPixmap
import pyqtgraph as pg

# 導入大腦與「全部抽離」的六大模組化分頁
from data_manager import CRMDataManager
from page_analysis import AnalysisPage
from page_customers import CustomersPage
from page_marketing import MarketingPage
from page_reports import ReportsPage # 【新導入】報表分頁

pg.setConfigOption('background', '#1c1e22')
pg.setConfigOption('foreground', '#8A929A')


class CRMSystem(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("顧客管理系統 CRM System")
        self.resize(1280, 780)
        
        self.data_manager = CRMDataManager()
        
        self.init_ui()
        self.update_dashboard_display()
        
    def init_ui(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #131517; }
            QLabel { color: #FFFFFF; font-family: "Microsoft JhengHei", "Segoe UI"; }
            QFrame#Sidebar { background-color: #17191C; border-right: 1px solid #1E2225; }
            QLineEdit#SearchInput {
                background-color: #1C1E22; border: 1px solid #2C3136;
                border-radius: 8px; padding: 6px 12px; color: #FFFFFF;
                font-family: "Microsoft JhengHei";
            }
        """)
        
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self.create_sidebar()
        main_layout.addWidget(self.sidebar)
        
        right_container = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(25, 15, 25, 25)
        right_layout.setSpacing(15)
        
        self.create_top_bar()
        right_layout.addLayout(self.top_bar_layout)
        
        self.main_content = QStackedWidget()
        self.create_pages()
        right_layout.addWidget(self.main_content)
        
        right_container.setLayout(right_layout)
        main_layout.addWidget(right_container)
        
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
        
    def create_sidebar(self):
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(180)
        self.sidebar.setStyleSheet("""
            QPushButton {
                background-color: transparent; color: #8A929A; border: none;
                border-radius: 8px; padding: 12px; text-align: left;
                font-size: 15px; font-weight: bold; margin: 4px 12px;
            }
            QPushButton:hover { background-color: #1E2226; color: #00FF87; }
            QPushButton:checked { background-color: #162E26; color: #00FF87; border-left: 3px solid #00FF87; }
        """)
        
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        
        logo_label = QLabel()
        logo_pixmap = QPixmap("LOGO.png")
        if not logo_pixmap.isNull():
            scaled_logo = logo_pixmap.scaledToWidth(145, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_logo)
            logo_label.setStyleSheet("margin-left: 15px; margin-top: 5px; margin-bottom: 25px;")
        else:
            logo_label.setText(" 🟩 CRM System")
            logo_label.setFont(QFont("Microsoft JhengHei", 16, QFont.Weight.Bold))
            logo_label.setStyleSheet("margin-left: 15px; margin-bottom: 25px; color: #00FF87;")
        sidebar_layout.addWidget(logo_label)
        
        self.sidebar_group = QButtonGroup(self)
        self.sidebar_group.setExclusive(True)
        
        menu_items = [
            ("目錄", 0, "home.png"),
            ("分析", 1, "Analytics.png"), 
            ("客戶", 2, "Customers.png"),
            ("銷售", 3, "Sales.png"),
            ("行銷", 4, "Marketing.png"),
            ("報表", 5, "Reports.png")
        ]
        
        for text, index, icon_name in menu_items:
            btn = QPushButton(f"  {text}")
            btn.setCheckable(True)
            if os.path.exists(icon_name):
                btn.setIcon(QIcon(icon_name))
                btn.setIconSize(QSize(20, 20))
            if index == 0: btn.setChecked(True)
                
            self.sidebar_group.addButton(btn, index)
            btn.clicked.connect(lambda checked, idx=index: self.switch_page(idx))
            sidebar_layout.addWidget(btn)
            
        sidebar_layout.addStretch()
        self.sidebar.setLayout(sidebar_layout)

    def create_top_bar(self):
        self.top_bar_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText("搜尋客戶姓名或公司名稱...")
        self.search_input.setFixedWidth(350)
        self.search_input.textChanged.connect(self.handle_global_search)
        
        user_info_layout = QHBoxLayout()
        user_name = QLabel("Alex R. (專題展示管理員)")
        user_name.setStyleSheet("color: #8A929A;")
        user_info_layout.addWidget(user_name)
        
        self.top_bar_layout.addWidget(self.search_input)
        self.top_bar_layout.addStretch()
        self.top_bar_layout.addLayout(user_info_layout)

    def handle_global_search(self, text):
        if hasattr(self, 'page_customers'):
            self.page_customers.refresh_table(text)

    def create_card(self, title, color):
        card = QFrame()
        card.setStyleSheet("background-color: #1C1E22; border: 1px solid #23272A; border-radius: 12px;")
        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(15, 15, 15, 15)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #8A929A; font-size: 13px; font-weight: bold;")
        
        val_label = QLabel("--")
        val_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        
        sub_label = QLabel("暫無資料")
        sub_label.setFont(QFont("Microsoft JhengHei", 10))
        sub_label.setStyleSheet(f"color: {color};")
        
        card_layout.addWidget(title_label)
        card_layout.addWidget(val_label)
        card_layout.addWidget(sub_label)
        card.setLayout(card_layout)
        return card, val_label, sub_label

    def create_pages(self):
        # Page 0: 目錄 (Dashboard)
        page_dashboard = QWidget()
        dashboard_layout = QVBoxLayout()
        dashboard_layout.setContentsMargins(0, 0, 0, 0)
        dashboard_layout.setSpacing(20)
        
        main_title = QLabel("顧客管理系統儀表板")
        main_title.setFont(QFont("Microsoft JhengHei", 18, QFont.Weight.Bold))
        dashboard_layout.addWidget(main_title)
        
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)
        
        self.c1, self.c1_val, self.c1_sub = self.create_card("營收", "#00FF87")
        self.c2, self.c2_val, self.c2_sub = self.create_card("流失率", "#00D2FF")
        self.c3, self.c3_val, self.c3_sub = self.create_card("平均訂單價值", "#00FF87")
        self.c4, self.c4_val, self.c4_sub = self.create_card("退貨率", "#00D2FF")
        
        cards_layout.addWidget(self.c1)
        cards_layout.addWidget(self.c2)
        cards_layout.addWidget(self.c3)
        cards_layout.addWidget(self.c4)
        dashboard_layout.addLayout(cards_layout)
        
        chart_frame = QFrame()
        chart_frame.setStyleSheet("background-color: #1C1E22; border-radius: 12px; border: 1px solid #23272A;")
        chart_layout = QVBoxLayout()
        chart_layout.setContentsMargins(20, 20, 20, 20)
        
        chart_title = QLabel("銷售趨勢與客戶留存")
        chart_title.setFont(QFont("Microsoft JhengHei", 14, QFont.Weight.Bold))
        chart_layout.addWidget(chart_title)
        
        self.chart_stack = QStackedWidget()
        self.empty_label = QLabel("📊 尚無銷售數據。請切換至『銷售』分頁輸入新商機以驅動系統。")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setStyleSheet("color: #5A626A; font-size: 14px;")
        
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.showGrid(x=False, y=True, alpha=0.1)
        
        self.chart_stack.addWidget(self.empty_label) 
        self.chart_stack.addWidget(self.plot_widget)  
        chart_layout.addWidget(self.chart_stack)
        chart_frame.setLayout(chart_layout)
        dashboard_layout.addWidget(chart_frame, stretch=1)
        page_dashboard.setLayout(dashboard_layout)
        
        # 模組化分頁組件實體化
        self.page_analysis = AnalysisPage(self.data_manager)
        self.page_customers = CustomersPage(self.data_manager)
        self.page_marketing = MarketingPage(self.data_manager)
        
        # 【關鍵整合點】Page 5: 導入最終的獨立報表管理分頁
        self.page_reports = ReportsPage(self.data_manager)
        
        # Page 3: 銷售
        self.page_sales = QWidget()
        sales_layout = QVBoxLayout()
        
        sales_title_layout = QHBoxLayout()
        sales_title = QLabel("業務商機會管線（Pipeline 看板）")
        sales_title.setFont(QFont("Microsoft JhengHei", 16, QFont.Weight.Bold))
        
        self.forecast_label = QLabel("加權預估業績總額: $0")
        self.forecast_label.setFont(QFont("Microsoft JhengHei", 13, QFont.Weight.Bold))
        self.forecast_label.setStyleSheet("color: #00D2FF; background-color: #1C1E22; padding: 6px 12px; border-radius: 6px;")
        
        sales_title_layout.addWidget(sales_title)
        sales_title_layout.addStretch()
        sales_title_layout.addWidget(self.forecast_label)
        sales_layout.addLayout(sales_title_layout)
        
        # 新增商機來源
        form_frame = QFrame()
        form_frame.setStyleSheet("background-color: #1C1E22; border-radius: 8px; border: 1px solid #2C3136;")
        form_layout = QHBoxLayout()
        form_layout.setContentsMargins(15, 10, 15, 10)
        
        form_label = QLabel("➕ 新增商機來源:")
        form_label.setStyleSheet("color: #00FF87; font-weight: bold;")
        
        self.input_client = QLineEdit()
        self.input_client.setPlaceholderText("客戶/專案名稱")
        self.input_client.setStyleSheet("background-color: #131517; border: 1px solid #23272A; color: white; padding: 5px; border-radius: 4px;")
        
        self.input_amount = QLineEdit()
        self.input_amount.setPlaceholderText("預估金額 (數字)")
        self.input_amount.setStyleSheet("background-color: #131517; border: 1px solid #23272A; color: white; padding: 5px; border-radius: 4px;")
        
        self.combo_stage = QComboBox()
        self.combo_stage.addItems(["初步洽談", "需求分析", "方案報價", "贏取合約", "輸單"])
        self.combo_stage.setStyleSheet("background-color: #131517; color: white; padding: 5px; border-radius: 4px; border: 1px solid #23272A;")
        
        btn_save_opp = QPushButton("儲存至資料庫")
        btn_save_opp.setStyleSheet("background-color: #162E26; color: #00FF87; border: 1px solid #00FF87; padding: 6px 12px; font-weight: bold; border-radius: 4px;")
        btn_save_opp.clicked.connect(self.save_new_opportunity)
        
        form_layout.addWidget(form_label)
        form_layout.addWidget(self.input_client, stretch=2)
        form_layout.addWidget(self.input_amount, stretch=1)
        form_layout.addWidget(self.combo_stage, stretch=1)
        form_layout.addWidget(btn_save_opp)
        form_frame.setLayout(form_layout)
        sales_layout.addWidget(form_frame)
        
        # 看板直欄
        self.kanban_layout = QHBoxLayout()
        self.kanban_columns = {}
        stages = ["初步洽談 (10%)", "需求分析 (30%)", "方案報價 (70%)", "贏取合約 (100%)", "輸單 (0%)"]
        
        for stage in stages:
            col_frame = QFrame()
            col_frame.setStyleSheet("background-color: #17191C; border-radius: 8px; border: 1px solid #23272A;")
            col_layout = QVBoxLayout()
            col_layout.setContentsMargins(10, 10, 10, 10)
            
            lbl = QLabel(stage)
            lbl.setFont(QFont("Microsoft JhengHei", 11, QFont.Weight.Bold))
            lbl.setStyleSheet("color: #8A929A; padding-bottom: 5px;")
            col_layout.addWidget(lbl)
            
            list_widget = QListWidget()
            list_widget.setStyleSheet("""
                QListWidget { background-color: transparent; border: none; }
                QListWidget::item { 
                    background-color: #1C1E22; border: 1px solid #2C3136; 
                    border-radius: 6px; padding: 10px; margin-bottom: 8px; color: #FFF; 
                }
                QListWidget::item:hover { border: 1px solid #00FF87; }
            """)
            col_layout.addWidget(list_widget)
            col_frame.setLayout(col_layout)
            
            self.kanban_layout.addWidget(col_frame)
            key = stage.split(" ")[0]
            self.kanban_columns[key] = list_widget
            
        sales_layout.addLayout(self.kanban_layout)
        self.page_sales.setLayout(sales_layout)

        # 依照左側 Sidebar 的六大分頁 Index 順序完整塞入
        self.main_content.addWidget(page_dashboard)    # Index 0 (目錄)
        self.main_content.addWidget(self.page_analysis) # Index 1 (分析)
        self.main_content.addWidget(self.page_customers)# Index 2 (客戶)
        self.main_content.addWidget(self.page_sales)   # Index 3 (銷售)
        self.main_content.addWidget(self.page_marketing) # Index 4 (行銷)
        self.main_content.addWidget(self.page_reports)  # Index 5 (終極關聯報表分頁)

    def save_new_opportunity(self):
        client = self.input_client.text().strip()
        amount_str = self.input_amount.text().strip()
        stage = self.combo_stage.currentText()
        try:
            amount = float(amount_str)
        except ValueError:
            QMessageBox.warning(self, "輸入錯誤", "預估金額必須填寫有效的數字！")
            return
        if not client:
            QMessageBox.warning(self, "輸入錯誤", "客戶/專案名稱不能留空！")
            return
            
        success = self.data_manager.add_opportunity(client, amount, stage)
        if success:
            self.update_dashboard_display()
            self.input_client.clear()
            self.input_amount.clear()
            QMessageBox.information(self, "成功", f"商機「{client}」已成功寫入實體資料庫檔案！")

    def update_dashboard_display(self):
        metrics = self.data_manager.metrics
        
        # 跨檔案分頁數據連動同步刷新
        self.page_analysis.refresh_charts()
        if hasattr(self, 'page_reports'):
            self.page_reports.refresh_report()
        if hasattr(self, 'page_customers'):
            self.page_customers.refresh_table(self.search_input.text())
        
        if not self.data_manager.has_data:
            self.c1_val.setText("--")
            self.c2_val.setText("--")
            self.c3_val.setText("--")
            self.c4_val.setText("--")
            self.chart_stack.setCurrentIndex(0) 
            self.forecast_label.setText("加權預估業績總額: $0")
            for lw in self.kanban_columns.values(): lw.clear()
        else:
            self.c1_val.setText(metrics["revenue"])
            self.c1_sub.setText("+1.5% vs 上個月")
            self.c2_val.setText(metrics["churn_rate"])
            self.c2_sub.setText("-0.1%")
            self.c3_val.setText(metrics["order_value"])
            self.c3_sub.setText("+2.3% vs 上個月")
            self.c4_val.setText(metrics["return_rate"])
            self.c4_sub.setText("-0.5%")
            
            self.plot_widget.clear()
            months = self.data_manager.months
            bg_bar = pg.BarGraphItem(x=months, height=self.data_manager.revenue_trend, width=0.5, brush='#00FF87')
            self.plot_widget.addItem(bg_bar)
            
            pen = pg.mkPen(color='#00D2FF', width=3)
            scaled_retention = [r/10 for r in self.data_manager.retention_trend]
            self.plot_widget.plot(months, scaled_retention, pen=pen, symbol='o', symbolSize=8, symbolBrush='#FFFFFF')
            self.chart_stack.setCurrentIndex(1) 

            forecast_amt = self.data_manager.get_forecasted_revenue()
            self.forecast_label.setText(f"加權預估業績總額: ${forecast_amt:,.0f}")
            
            for lw in self.kanban_columns.values(): lw.clear()
            for opp in self.data_manager.opportunities:
                stage_key = opp["stage"]
                if stage_key in self.kanban_columns:
                    card_text = f"📋 {opp['client']}\n💰 金額: ${opp['amount']:,}"
                    item = QListWidgetItem(card_text)
                    self.kanban_columns[stage_key].addItem(item)

    def switch_page(self, index):
        self.main_content.setCurrentIndex(index)
        # 每次切換至報表分頁時，重新拉取最新資料庫變更
        if index == 5 and hasattr(self, 'page_reports'):
            self.page_reports.refresh_report()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CRMSystem()
    window.show()
    sys.exit(app.exec())

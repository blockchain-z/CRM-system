# page_customers.py
import pyqtgraph as pg
import numpy as np
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
                             QLineEdit, QComboBox, QPushButton, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QMessageBox, QTabWidget, 
                             QAbstractItemView, QFileDialog, QDialog, QTextEdit, QRadioButton, QButtonGroup)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
from customer_dashboard import CustomerDashboardDialog 


  # =========================================================
# 📝 1. 手動「新增/修改客戶資料」專用彈出式表單視窗（修正版：確保標籤在上）
# =========================================================
class AddCustomerDialog(QDialog):
    def __init__(self, data_manager, customer_id=None, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.customer_id = customer_id 
        self.setWindowTitle("編輯客戶五大維度輪廓資料 | CRM System")
        self.resize(950, 480) 
        self.setStyleSheet("QDialog { background-color: #131517; }")
        self.init_ui()
        if self.customer_id:
            self.load_target_data()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(15)

        label_style = "color: #00FF87; font-weight: bold; font-family: 'Microsoft JhengHei'; font-size: 13px; margin-bottom: 3px;"
        input_style = "background-color: #1C1E22; border: 1px solid #2C3136; color: white; padding: 8px; border-radius: 4px; font-family: 'Microsoft JhengHei';"

        # 定義生成「標籤+輸入框」的函式，強制垂直排列
        def create_field(label_text, placeholder):
            layout = QVBoxLayout()
            layout.setSpacing(5) # 標籤與輸入框的緊湊距離
            lbl = QLabel(label_text)
            lbl.setStyleSheet(label_style)
            line = QLineEdit()
            line.setPlaceholderText(placeholder)
            line.setStyleSheet(input_style)
            layout.addWidget(lbl)
            layout.addWidget(line)
            return layout, line

        # 區塊一
        sec1_title = QLabel("🆔 身份基本資料維度")
        sec1_title.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: bold; margin-bottom: 10px;")
        main_layout.addWidget(sec1_title)
        
        row1 = QHBoxLayout()
        # 這裡將所有欄位並排，但每個欄位都是一個垂直佈局 (標籤在上)
        l1, self.input_name = create_field("姓名：", "請輸入姓名")
        l2, self.input_phone = create_field("電話：", "請輸入電話")
        l3, self.input_email = create_field("Email：", "請輸入電子郵件")
        l4, self.input_company = create_field("公司：", "請輸入公司名稱")
        l5, self.input_social = create_field("社群：", "LINE / IG")
        row1.addLayout(l1); row1.addLayout(l2); row1.addLayout(l3); row1.addLayout(l4); row1.addLayout(l5)
        main_layout.addLayout(row1)

        # 區塊二
        sec2_title = QLabel("📊 背景特徵與交易行為維度")
        sec2_title.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: bold; margin-top: 15px; margin-bottom: 10px;")
        main_layout.addWidget(sec2_title)

        row2 = QHBoxLayout()
        l6, self.input_birthday = create_field("生日：", "MM-DD")
        l7, self.input_location = create_field("地區：", "居住地區")
        l8, self.input_products = create_field("商品：", "偏好品項")
        
       # 性別單選按鈕組合 (顏色修正為與其他標題一致)
        gender_box = QVBoxLayout()
        lbl_gender = QLabel("性別：")
        lbl_gender.setStyleSheet(label_style) # 使用統一的標題樣式 (綠色)
        gender_box.addWidget(lbl_gender)
        
        g_row = QHBoxLayout()
        self.radio_male = QRadioButton("男")
        self.radio_female = QRadioButton("女")
        self.radio_other = QRadioButton("不透露")
        self.radio_other.setChecked(True)
        

        radio_style = """
            QRadioButton { 
                color: #00FF87; 
                font-family: 'Microsoft JhengHei'; 
                font-weight: bold; 
                font-size: 13px;
            } 
            QRadioButton::indicator:unchecked { 
                border: 1px solid #2C3136; 
                border-radius: 6px; 
            }
            QRadioButton::indicator:checked { 
                background-color: #162E26; 
                border: 1px solid #00FF87; 
                border-radius: 6px; 
            }
            QRadioButton:hover { color: #FFFFFF; }
        """
        self.radio_male.setStyleSheet(radio_style)
        self.radio_female.setStyleSheet(radio_style)
        self.radio_other.setStyleSheet(radio_style)
        
        g_row.addWidget(self.radio_male)
        g_row.addWidget(self.radio_female)
        g_row.addWidget(self.radio_other)
        gender_box.addLayout(g_row)
        # 等級下拉選單
        level_box = QVBoxLayout()
        level_box.addWidget(QLabel("等級：").setStyleSheet(label_style))
        self.combo_level = QComboBox()
        self.combo_level.addItems(["核心 VIP 客戶", "重要深耕客戶", "一般價值客戶", "潛在機會客戶"])
        self.combo_level.setStyleSheet(input_style.replace("padding: 8px;", "padding: 5px;"))
        level_box.addWidget(self.combo_level)

        row2.addLayout(l6); row2.addLayout(gender_box); row2.addLayout(l7); row2.addLayout(l8); row2.addLayout(level_box)
        main_layout.addLayout(row2)

        # 區塊三
        sec3_title = QLabel("👣 數位軌跡與服務紀錄維度")
        sec3_title.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: bold; margin-top: 15px; margin-bottom: 10px;")
        main_layout.addWidget(sec3_title)

        row3 = QHBoxLayout()
        l9, self.input_tracks = create_field("數位軌跡：", "官網足跡/互動紀錄")
        l10, self.input_memo = create_field("服務紀錄：", "拜訪大綱/客訴備註")
        row3.addLayout(l9); row3.addLayout(l10)
        main_layout.addLayout(row3)
        
        # 底層按鈕
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("確認儲存送出")
        btn_save.setStyleSheet("background-color: #162E26; color: #00FF87; border: 1px solid #00FF87; padding: 10px 30px; font-weight: bold; border-radius: 4px;")
        btn_save.clicked.connect(self.save_data)
        btn_close = QPushButton("取消關閉")
        btn_close.setStyleSheet("background-color: #2C3136; color: #FFFFFF; padding: 10px 20px; border-radius: 4px;")
        btn_close.clicked.connect(self.reject)
        btn_layout.addStretch(); btn_layout.addWidget(btn_save); btn_layout.addWidget(btn_close)
        main_layout.addLayout(btn_layout)
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_close)
        main_layout.addLayout(btn_layout)

    def load_target_data(self):
        all_data = self.data_manager.get_all_customers()
        target = next((c for c in all_data if c["id"] == self.customer_id), None)
        if target:
            self.input_name.setText(target["name"])
            self.input_phone.setText(target["phone"])
            self.input_email.setText(target["email"])
            self.input_company.setText(target["company"])
            self.input_social.setText(target["social_id"])
            self.input_birthday.setText(target["birthday"])
            self.input_location.setText(target["location"])
            self.input_products.setText(target["product_records"])
            self.combo_level.setCurrentText(target["level"])
            self.input_tracks.setText(target["web_tracks"])
            self.input_memo.setText(target["memo"])
            if target["gender"] == "男": self.radio_male.setChecked(True)
            elif target["gender"] == "女": self.radio_female.setChecked(True)
            else: self.radio_other.setChecked(True)

    def save_data(self):
        name = self.input_name.text().strip()
        if not name or "姓名" in name:
            QMessageBox.warning(self, "儲存失敗", "❌ 錯誤提示：客戶姓名為必填欄位！")
            return

        selected_gender = "不透露"
        if self.radio_male.isChecked(): selected_gender = "男"
        elif self.radio_female.isChecked(): selected_gender = "女"

        data_dict = {
            "name": name, "phone": self.input_phone.text().strip(), "email": self.input_email.text().strip(),
            "company": self.input_company.text().strip(), "social_id": self.input_social.text().strip(),
            "birthday": self.input_birthday.text().strip(), "gender": selected_gender,
            "location": self.input_location.text().strip(), "product_records": self.input_products.text().strip(),
            "web_tracks": self.input_tracks.text().strip(), "memo": self.input_memo.text().strip(), "level": self.combo_level.currentText()
        }

        if self.customer_id is None:
            if self.data_manager.add_customer(data_dict):
                QMessageBox.information(self, "新增成功", f"🎉 成功：客戶「{name}」已成功記錄至資料庫！")
                self.accept()
        else:
            data_dict["id"] = self.customer_id
            if self.data_manager.update_customer(data_dict):
                QMessageBox.information(self, "修改成功", f"✏️ 成功：客戶「{name}」的歷史紀錄已更新！")
                self.accept()


# =========================================================
# 🛒 2. 特定客戶「訂單歷史紀錄與管理」獨立彈窗
# =========================================================
class OrderManagerDialog(QDialog):
    def __init__(self, data_manager, customer_data, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.cust = customer_data
        self.setWindowTitle(f"訂單流水帳明細管理 - 顧客: {self.cust['name']}")
        self.resize(650, 450)
        self.setStyleSheet("QDialog { background-color: #131517; }")
        self.init_ui()
        self.refresh_order_table()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        
        lbl_info = QLabel(f"🛒 訂單交易維度登錄區 ({self.cust['company'] if self.cust['company'] else '個人客戶'})")
        lbl_info.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        lbl_info.setStyleSheet("color: #00FF87;")
        layout.addWidget(lbl_info)
        
        add_frame = QFrame()
        add_frame.setStyleSheet("background-color: #1C1E22; border-radius: 6px; border: 1px solid #2C3136;")
        add_layout = QHBoxLayout(add_frame)
        
        input_style = "background-color: #131517; border: 1px solid #2C3136; color: white; padding: 5px; border-radius: 4px;"
        self.input_prod = QLineEdit(); self.input_prod.setPlaceholderText("品項名稱*"); self.input_prod.setStyleSheet(input_style)
        self.input_amt = QLineEdit(); self.input_amt.setPlaceholderText("金額 (純數字)*"); self.input_amt.setStyleSheet(input_style)
        self.input_date = QLineEdit(); self.input_date.setPlaceholderText("日期 YYYY-MM-DD"); self.input_date.setStyleSheet(input_style)
        self.input_date.setText("2026-06-21") 
        
        btn_save_order = QPushButton("紀錄訂單")
        btn_save_order.setStyleSheet("background-color: #162E26; color: #00FF87; border: 1px solid #00FF87; font-weight: bold; padding: 5px 12px;")
        btn_save_order.clicked.connect(self.save_new_order)
        
        add_layout.addWidget(self.input_prod)
        add_layout.addWidget(self.input_amt)
        add_layout.addWidget(self.input_date)
        add_layout.addWidget(btn_save_order)
        layout.addWidget(add_frame)
        
        self.order_table = QTableWidget()
        self.order_table.setColumnCount(3)
        self.order_table.setHorizontalHeaderLabels(["交易購買日期", "商品品項細節", "實質交易金額"])
        self.order_table.setStyleSheet("""
            QTableWidget { background-color: #1C1E22; color: white; border-radius: 6px; font-size: 12px; }
            QHeaderView::section { background-color: #17191C; color: #8A929A; font-weight: bold; }
        """)
        self.order_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.order_table.verticalHeader().setVisible(False)
        layout.addWidget(self.order_table)
        
        btn_close = QPushButton("關閉返回")
        btn_close.setStyleSheet("background-color: #2C3136; color: white; padding: 6px;")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)

    def save_new_order(self):
        prod = self.input_prod.text().strip()
        date_str = self.input_date.text().strip()
        try:
            amt = float(self.input_amt.text().strip())
        except ValueError:
            QMessageBox.warning(self, "錯誤", "❌ 訂單金額必須為有效的數字。")
            return
        if not prod:
            QMessageBox.warning(self, "錯誤", "❌ 品項名稱不能空白。")
            return
            
        if self.data_manager.add_order(self.cust["id"], prod, amt, date_str):
            self.input_prod.clear()
            self.input_amt.clear()
            self.refresh_order_table()
            if self.parentWidget() and hasattr(self.parentWidget(), 'refresh_table'):
                self.parentWidget().refresh_table()
        else:
            QMessageBox.critical(self, "錯誤", "❌ 資料庫追加訂單時失敗。")

    def refresh_order_table(self):
        orders = self.data_manager.get_customer_orders(self.cust["id"])
        self.order_table.setRowCount(len(orders))
        for row_idx, ord_item in enumerate(orders):
            self.order_table.setItem(row_idx, 0, QTableWidgetItem(ord_item["order_date"]))
            self.order_table.setItem(row_idx, 1, QTableWidgetItem(ord_item["product_name"]))
            self.order_table.setItem(row_idx, 2, QTableWidgetItem(f"${ord_item['amount']:,.0f}"))


# =========================================================
# 🗂️ 3. 顧客 360° 檔案概覽彈出視窗 (QDialog)
# =========================================================
class CustomerProfileDialog(QDialog):
    def __init__(self, customer_data=None, parent=None):
        super().__init__(parent)
        self.cust = customer_data 
        self.setWindowTitle("顧客 360 檔案概覽 | CRM System")
        self.resize(1150, 700)
        self.setStyleSheet("QDialog { background-color: #131517; }")
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        header_layout = QHBoxLayout()
        title_lbl = QLabel("顧客 360 檔案概覽")
        title_lbl.setFont(QFont("Microsoft JhengHei", 16, QFont.Weight.Bold))
        title_lbl.setStyleSheet("color: #FFFFFF;")
        display_name = self.cust["name"] if self.cust else "未選取 (系統演示)"
        user_badge = QLabel(f"👤 顧客檔案: {display_name}"); user_badge.setStyleSheet("color: #8A929A; background-color: #1C1E22; padding: 6px 12px; border-radius: 6px;")
        header_layout.addWidget(title_lbl); header_layout.addStretch(); header_layout.addWidget(user_badge)
        main_layout.addLayout(header_layout)

        cards_layout = QHBoxLayout(); cards_layout.setSpacing(15)
        if self.cust:
            spend_val = self.cust["total_spend"]
            clv_val = spend_val * 1.8
            orders_mock = "15" if spend_val > 0 else "0"
            usage_mock = "85%" if spend_val > 0 else "0%"
            spend_str = f"${spend_val:,.0f}+"; clv_str = f"${clv_val:,.0f}+"
        else:
            orders_mock = "0"; usage_mock = "0%"; spend_str = "$0"; clv_str = "$0"

        cards_layout.addWidget(self.create_sparkline_card("顧客生命週期價值 (CLV)", clv_str, "+12.4% vs 上個月", "#00FF87"))
        cards_layout.addWidget(self.create_sparkline_card("近期訂單數", orders_mock, "⚡ 即時連線", "#00D2FF"))
        cards_layout.addWidget(self.create_sparkline_card("產品使用率", usage_mock, "📈 正常使用", "#00FF87"))
        cards_layout.addWidget(self.create_sparkline_card("總花費", spend_str, "+15.57% vs 上個月", "#00FF87"))
        main_layout.addLayout(cards_layout)

        bottom_layout = QHBoxLayout(); bottom_layout.setSpacing(15)
        left_frame = QFrame(); left_frame.setStyleSheet("background-color: #1C1E22; border: 1px solid #23272A; border-radius: 12px;")
        left_vbox = QVBoxLayout(left_frame); left_vbox.addWidget(QLabel("顧客細分與流失風險"))
        
        pie_widget = pg.GraphicsLayoutWidget(); plot = pie_widget.addPlot(); plot.hideAxis('left'); plot.hideAxis('bottom')
        angles = np.linspace(0, 2*np.pi, 100)
        risk_pct = 75 if (not self.cust or self.cust["total_spend"] == 0) else 15 
        split_idx = int(risk_pct)
        plot.plot(np.cos(angles[:split_idx])*3, np.sin(angles[:split_idx])*3, pen=pg.mkPen('#FF3B30', width=12))
        plot.plot(np.cos(angles[split_idx:])*3, np.sin(angles[split_idx:])*3, pen=pg.mkPen('#00FF87', width=12))
        text = pg.TextItem(html=f'<div style="text-align: center;"><span style="color: #ffffff; font-size: 22pt; font-weight: bold;">{risk_pct}%</span><br><span style="color: #8A929A; font-size: 11pt;">流失風險</span></div>', anchor=(0.5, 0.5))
        plot.addItem(text); text.setPos(0, 0); left_vbox.addWidget(pie_widget)
        
        level_str = self.cust['level'] if self.cust else "未指定"
        lbl_desc = QLabel(f"顧客細分狀態：\n  - 等級: {level_str}\n  - 特徵標籤: 購物車 / 銷售 / 退貨請求")
        lbl_desc.setStyleSheet("color: #8A929A; font-size: 13px;")
        left_vbox.addWidget(lbl_desc)

        right_frame = QFrame(); right_frame.setStyleSheet("background-color: #1C1E22; border: 1px solid #23272A; border-radius: 12px;")
        right_vbox = QVBoxLayout(right_frame); right_vbox.addWidget(QLabel("顧客接觸點\nTouchpoints"))
        timeline_box = QTextEdit(); timeline_box.setReadOnly(True); timeline_box.setStyleSheet("background-color: transparent; border: none; color: white;")
        memo_str = self.cust['memo'] if (self.cust and self.cust['memo']) else "暫無特殊溝通備註"
        timeline_box.setHtml(f"<br><br><div style='margin-left: 40px; border-left: 3px solid #00FF87; padding-left: 20px;'><div style='background-color: #162E26; border: 1px solid #00FF87; color: #00FF87; padding: 12px; border-radius: 6px; width: 220px; font-size: 14px; font-weight: bold;'> 🛒 購物車互動觸發</div><div style='color: #8A929A; font-size: 11px; margin: 8px 0 25px 5px;'>● 線上數位足跡自動採集</div><div style='background-color: #2D1A1E; border: 1px solid #FF3B30; color: #FF3B30; padding: 12px; border-radius: 6px; width: 220px; font-size: 14px; font-weight: bold;'> ↩️ 售後退貨請求備忘</div><div style='color: #8A929A; font-size: 11px; margin: 8px 0 5px 5px;'>● 歷史溝通備註: {memo_str}</div></div>")
        right_vbox.addWidget(timeline_box)

        bottom_layout.addWidget(left_frame, stretch=1); bottom_layout.addWidget(right_frame, stretch=1)
        main_layout.addLayout(bottom_layout)

    def create_sparkline_card(self, title, val, sub, color):
        card = QFrame(); card.setStyleSheet("QFrame { background-color: #1C1E22; border: 1px solid #23272A; border-radius: 12px; }")
        vbox = QVBoxLayout(card)
        vbox.addWidget(QLabel(title))
        lbl_val = QLabel(val); lbl_val.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold)); lbl_val.setStyleSheet("color: white;"); vbox.addWidget(lbl_val)
        spark_widget = pg.GraphicsLayoutWidget(); spark_widget.setFixedHeight(45); p = spark_widget.addPlot(); p.hideAxis('left'); p.hideAxis('bottom')
        p.plot(np.sin(np.linspace(0, 10, 15)), pen=pg.mkPen(color, width=2))
        vbox.addWidget(spark_widget); vbox.addWidget(QLabel(sub))
        return card


# =========================================================
# 👥 4. 主畫面客戶名單管理分頁 (CustomersPage) —— 100% 滿版
# =========================================================
class CustomersPage(QWidget):
    def __init__(self, data_manager, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.init_ui()
        self.refresh_table() 
        
    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)
        
        title = QLabel("客戶名單管理核心（CRM 5大核心維度輪廓維護）")
        title.setFont(QFont("Microsoft JhengHei", 16, QFont.Weight.Bold))
        main_layout.addWidget(title)
        
        tools_frame = QFrame()
        tools_frame.setStyleSheet("background-color: #1C1E22; border-radius: 8px; border: 1px solid #2C3136;")
        tools_layout = QHBoxLayout(tools_frame)
        tools_layout.setContentsMargins(12, 10, 12, 10)
        
        btn_add_pop = QPushButton("➕ 新增客戶資料")
        btn_add_pop.setStyleSheet("background-color: #162E26; color: #00FF87; border: 1px solid #00FF87; padding: 8px 20px; font-weight: bold;")
        btn_add_pop.clicked.connect(self.open_add_customer_popup)
        
        btn_preview_profile = QPushButton("👤 預覽顧客 360 檔案彈窗")
        btn_preview_profile.setStyleSheet("background-color: #162A3A; color: #00D2FF; border: 1px solid #00D2FF; padding: 8px 15px; font-weight: bold;")
        btn_preview_profile.clicked.connect(lambda: self.popup_customer_profile(None))

        btn_open_dashboard = QPushButton("📊 開啟客群分析矩陣")
        btn_open_dashboard.setStyleSheet("background-color: #2F1A35; color: #E500FF; border: 1px solid #E500FF; padding: 8px 15px; font-weight: bold;")
        btn_open_dashboard.clicked.connect(self.open_dashboard_popup)
        
        btn_import_excel = QPushButton("📥 匯入 Excel 試算表")
        btn_import_excel.setStyleSheet("background-color: #1A2B35; color: #00D2FF; border: 1px solid #00D2FF; padding: 8px 15px; font-weight: bold;")
        btn_import_excel.clicked.connect(self.action_import_excel)
        
        btn_export_excel = QPushButton("📤 匯出 Excel 報表")
        btn_export_excel.setStyleSheet("background-color: #2B261A; color: #FFB300; border: 1px solid #FFB300; padding: 8px 15px; font-weight: bold;")
        btn_export_excel.clicked.connect(self.action_export_excel)
        
        tools_layout.addWidget(btn_add_pop)
        tools_layout.addWidget(btn_preview_profile)
        tools_layout.addWidget(btn_open_dashboard)
        tools_layout.addSpacing(15)
        tools_layout.addWidget(btn_import_excel)
        tools_layout.addWidget(btn_export_excel)
        tools_layout.addStretch()
        main_layout.addWidget(tools_frame)
        
        self.customer_tabs = QTabWidget()
        self.customer_tabs.tabBar().hide() 
        self.customer_tabs.setStyleSheet("QTabWidget::pane { border: none; background-color: #131517; }")

        self.tab_table = QWidget()
        table_page_layout = QVBoxLayout(self.tab_table)
        table_page_layout.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget()
        self.table.setColumnCount(8) 
        self.table.setHorizontalHeaderLabels(["ID", "客戶姓名", "聯絡電話", "所屬公司", "累積消費金額", "歷史偏好品項", "分群等級", "功能操作"])
        
        self.table.setStyleSheet("""
            QTableWidget { background-color: #1C1E22; border: 1px solid #23272A; gridline-color: #2C3136; color: #FFFFFF; font-family: "Microsoft JhengHei"; font-size: 13px; border-radius: 8px; }
            QHeaderView::section { background-color: #17191C; color: #8A929A; padding: 8px; font-weight: bold; border: 1px solid #23272A; }
            QTableWidget::item { padding: 4px; } QTableWidget::item:hover { background-color: #23272A; }
        """)
        
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.doubleClicked.connect(self.handle_table_double_click)
        
        table_page_layout.addWidget(self.table)
        self.customer_tabs.addTab(self.tab_table, "數據大表")
        main_layout.addWidget(self.customer_tabs)

    def refresh_table(self, keyword=""):
        customers = self.data_manager.get_all_customers(keyword)
        self.table.setRowCount(len(customers))
        
        for row_idx, cust in enumerate(customers):
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(cust["id"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(cust["name"]))
            self.table.setItem(row_idx, 2, QTableWidgetItem(cust["phone"] if cust["phone"] else "--"))
            self.table.setItem(row_idx, 3, QTableWidgetItem(cust["company"] if cust["company"] else "--"))
            self.table.setItem(row_idx, 4, QTableWidgetItem(f"${cust['total_spend']:,.0f}"))
            self.table.setItem(row_idx, 5, QTableWidgetItem(cust["product_records"] if cust["product_records"] else "--"))
            
            level_item = QTableWidgetItem(cust["level"])
            level_item.setForeground(QColor("#00FF87") if "VIP" in cust["level"] else QColor("#00D2FF"))
            self.table.setItem(row_idx, 6, level_item)
            
            control_widget = QWidget(); control_layout = QHBoxLayout()
            control_layout.setContentsMargins(5, 2, 5, 2); control_layout.setSpacing(4)
            
            btn_edit = QPushButton("修改")
            btn_edit.setFixedSize(45, 24)
            btn_edit.setStyleSheet("background-color: #122B3A; color: #00D2FF; font-weight: bold; font-size:11px;")
            btn_edit.clicked.connect(lambda checked, cid=cust["id"]: self.handle_row_edit_click(cid))
            
            btn_order = QPushButton("訂單")
            btn_order.setFixedSize(45, 24)
            btn_order.setStyleSheet("background-color: #162E26; color: #00FF87; font-weight: bold; font-size:11px;")
            btn_order.clicked.connect(lambda checked, cdata=cust: self.handle_row_order_click(cdata))
            
            btn_del = QPushButton("刪除")
            btn_del.setFixedSize(45, 24)
            btn_del.setStyleSheet("background-color: #2D1A1E; color: #FF3B30; font-weight: bold; font-size:11px;")
            btn_del.clicked.connect(lambda checked, cid=cust["id"], cname=cust["name"]: self.handle_row_delete_click(cid, cname))
            
            control_layout.addWidget(btn_edit); control_layout.addWidget(btn_order); control_layout.addWidget(btn_del); control_layout.addStretch()
            control_widget.setLayout(control_layout)
            self.table.setCellWidget(row_idx, 7, control_widget)

    def open_add_customer_popup(self):
        dialog = AddCustomerDialog(self.data_manager, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted: self.refresh_table()

    def handle_row_edit_click(self, customer_id):
        dialog = AddCustomerDialog(self.data_manager, customer_id=customer_id, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted: self.refresh_table()

    def handle_row_order_click(self, cust_data):
        dialog = OrderManagerDialog(self.data_manager, cust_data, parent=self)
        dialog.exec()
        self.refresh_table()

    def handle_table_double_click(self, index):
        row = index.row()
        customer_id = int(self.table.item(row, 0).text())
        all_data = self.data_manager.get_all_customers()
        target = next((c for c in all_data if c["id"] == customer_id), None)
        self.popup_customer_profile(target)

    def popup_customer_profile(self, target_data=None):
        dialog = CustomerProfileDialog(target_data, self)
        dialog.exec()

    def open_dashboard_popup(self):
        dialog = CustomerDashboardDialog(self.data_manager, self)
        dialog.exec()

    def handle_row_delete_click(self, customer_id, name):
        reply = QMessageBox.question(self, "確認刪除", f"⚠️ 警告：您確定要永久移除「{name}」嗎？", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            if self.data_manager.delete_customer(customer_id): self.refresh_table()

    def action_export_excel(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "導出客戶 Excel 報表", "", "Excel 試算表 (*.xlsx)")
        if file_path and self.data_manager.export_to_excel(file_path): QMessageBox.information(self, "匯出成功", "導出成功！")

    def action_import_excel(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "匯入客戶 Excel 資料", "", "Excel 試算表 (*.xlsx)")
        if file_path and self.data_manager.import_from_excel(file_path): self.refresh_table()
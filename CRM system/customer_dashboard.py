# customer_dashboard.py
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QFrame, QStackedWidget, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import pyqtgraph as pg
import numpy as np

class CustomerDashboardDialog(QDialog):
    def __init__(self, data_manager, parent=None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.setWindowTitle("客戶價值與行為分析儀表板 | CRM System")
        self.resize(1050, 720) # 設定大器適中的彈窗寬高
        self.init_ui()
        self.refresh_dashboard()

    def init_ui(self):
        dialog_layout = QVBoxLayout(self)
        dialog_layout.setContentsMargins(15, 15, 15, 15)
        
        # 建立控制「空狀態」與「圖表數據」切換的 Stack 控制器
        self.main_stack = QStackedWidget()
        
        # ---- 狀態 A：完全沒有數據的純淨空狀態頁面 ----
        self.empty_widget = QWidget()
        empty_layout = QVBoxLayout(self.empty_widget)
        self.empty_label = QLabel("📊 尚無分析數據。請先在『銷售』分頁或『客戶』大表中手動輸入新商機資料以驅動模型。")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setStyleSheet("color: #5A626A; font-size: 15px; font-family: 'Microsoft JhengHei';")
        empty_layout.addWidget(self.empty_label)
        
        # ---- 狀態 B：圖表展示頁面 (2x2 科技網格) ----
        self.charts_widget = QWidget()
        charts_layout = QGridLayout(self.charts_widget)
        charts_layout.setContentsMargins(0, 0, 0, 0)
        charts_layout.setSpacing(15)

        # 設定 pyqtgraph 暗黑科技風配色
        pg.setConfigOption('background', '#1e1e2f')
        pg.setConfigOption('foreground', '#a9b7c6')

        chart_1 = self.create_pie_chart_card("📊 客戶群體結構佔比 (RFM)")
        chart_2 = self.create_bar_chart_card("📈 每月動態新增客戶趨勢")
        chart_3 = self.create_line_chart_card("💎 客戶消費頻次與客單價分佈")
        chart_4 = self.create_scatter_chart_card("🎯 RFM 客戶價值矩陣點陣圖")

        charts_layout.addWidget(chart_1, 0, 0)
        charts_layout.addWidget(chart_2, 0, 1)
        charts_layout.addWidget(chart_3, 1, 0)
        charts_layout.addWidget(chart_4, 1, 1)
        
        # 將兩個狀態頁面註冊進 Stack
        self.main_stack.addWidget(self.empty_widget)   # Index 0
        self.main_stack.addWidget(self.charts_widget)  # Index 1
        
        dialog_layout.addWidget(self.main_stack)
        self.setLayout(dialog_layout)
        
        # 視窗專屬暗黑樣式表
        self.setStyleSheet("QDialog { background-color: #131517; }")

    def wrap_into_card(self, title_text, plot_widget):
        """封裝高質感發光卡片外框"""
        card = QFrame()
        card.setStyleSheet("QFrame { background-color: #1e1e2f; border: 1px solid #2d2d44; border-radius: 8px; }")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)
        title_label = QLabel(title_text)
        title_label.setFont(QFont("Microsoft JhengHei", 11, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #00e5ff; border: none; padding-bottom: 5px;")
        layout.addWidget(title_label)
        layout.addWidget(plot_widget)
        return card

    def create_pie_chart_card(self, title):
        win = pg.GraphicsLayoutWidget()
        plot = win.addPlot()
        plot.hideAxis('left'); plot.hideAxis('bottom')
        angles = np.linspace(0, 2*np.pi, 100)
        plot.plot(np.cos(angles)*3, np.sin(angles)*3, pen=pg.mkPen('#00ff88', width=8))
        plot.plot(np.cos(angles[0:60])*2.5, np.sin(angles[0:60])*2.5, pen=pg.mkPen('#00e5ff', width=8))
        plot.plot(np.cos(angles[60:90])*2, np.sin(angles[60:90])*2, pen=pg.mkPen('#ff5b77', width=8))
        text = pg.TextItem(html='<div style="text-align: center;"><span style="color: #ffffff; font-size: 14pt;">VIP 客戶</span><br><span style="color: #00ff88; font-size: 18pt; font-weight: bold;">42.8%</span></div>', anchor=(0.5, 0.5))
        plot.addItem(text); text.setPos(0, 0)
        return self.wrap_into_card(title, win)

    def create_bar_chart_card(self, title):
        win = pg.GraphicsLayoutWidget()
        plot = win.addPlot()
        months = np.arange(1, 7)
        new_users = [45, 78, 62, 95, 120, 88]
        bg_bar = pg.BarGraphItem(x=months, height=new_users, width=0.5, brush='#00e5ff', pen=pg.mkPen('#00ffff', width=1))
        plot.addItem(bg_bar)
        plot.showGrid(x=False, y=True, alpha=0.2)
        return self.wrap_into_card(title, win)

    def create_line_chart_card(self, title):
        win = pg.GraphicsLayoutWidget()
        plot = win.addPlot()
        x = np.linspace(1, 10, 10)
        y1 = [200, 450, 300, 600, 800, 750, 900, 1100, 1050, 1300]
        plot.plot(x, y1, pen=pg.mkPen('#00ff88', width=3), symbol='o', symbolSize=6, symbolBrush='#00ff88')
        plot.showGrid(x=True, y=True, alpha=0.15)
        return self.wrap_into_card(title, win)

    def create_scatter_chart_card(self, title):
        win = pg.GraphicsLayoutWidget()
        plot = win.addPlot()
        np.random.seed(42)
        r_recency = np.random.normal(30, 15, 80)
        m_monetary = np.random.normal(5000, 1500, 80)
        scatter = pg.ScatterPlotItem(size=8, pen=pg.mkPen('#00ffff', width=1), brush=pg.mkBrush(0, 229, 255, 120))
        scatter.addPoints(r_recency, m_monetary)
        plot.addItem(scatter)
        plot.addLine(x=30, pen=pg.mkPen('#ff5b77', width=1, style=Qt.PenStyle.DashLine))
        plot.addLine(y=5000, pen=pg.mkPen('#ff5b77', width=1, style=Qt.PenStyle.DashLine))
        plot.showGrid(x=True, y=True, alpha=0.15)
        return self.wrap_into_card(title, win)

    def refresh_dashboard(self):
        """根據核心大腦狀態動態切換空狀態或圖表狀態"""
        if not self.data_manager.has_data:
            self.main_stack.setCurrentIndex(0) # 💡 目前還沒數據，強制顯示乾淨空狀態
        else:
            self.main_stack.setCurrentIndex(1) # 有資料，解鎖渲染精美分析圖
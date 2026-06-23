# page_analysis.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QStackedWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import pyqtgraph as pg

class AnalysisPage(QWidget):
    def __init__(self, data_manager):
        super().__init__()
        self.data_manager = data_manager
        self.init_ui()
        
    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(20)
        
        title = QLabel("進階數據分析模型（CRM Analytics）")
        title.setFont(QFont("Microsoft JhengHei", 16, QFont.Weight.Bold))
        main_layout.addWidget(title)
        
        self.analysis_stack = QStackedWidget()
        
        # 狀態 A：空狀態
        self.empty_label = QLabel("📊 尚無分析數據。請先輸入新商機或匯入初始資料庫。")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setStyleSheet("color: #5A626A; font-size: 14px;")
        self.analysis_stack.addWidget(self.empty_label) 
        
        # 狀態 B：分析面板主佈局
        charts_widget = QWidget()
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)
        
        # 左圖：RFM
        rfm_frame = QFrame()
        rfm_frame.setStyleSheet("background-color: #1C1E22; border-radius: 12px; border: 1px solid #23272A;")
        rfm_layout = QVBoxLayout()
        rfm_layout.setContentsMargins(15, 15, 15, 15)
        
        rfm_title = QLabel("RFM 模型：顧客消費貢獻度分佈")
        rfm_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        rfm_layout.addWidget(rfm_title)
        
        self.rfm_plot = pg.PlotWidget()
        self.rfm_plot.setLabel('bottom', '最近消費天數 (Recency)', color='#8A929A')
        self.rfm_plot.setLabel('left', '消費頻率 (Frequency)', color='#8A929A')
        rfm_layout.addWidget(self.rfm_plot)
        rfm_frame.setLayout(rfm_layout)
        
        # 右圖：顧客細分
        seg_frame = QFrame()
        seg_frame.setStyleSheet("background-color: #1C1E22; border-radius: 12px; border: 1px solid #23272A;")
        seg_layout = QVBoxLayout()
        seg_layout.setContentsMargins(15, 15, 15, 15)
        
        seg_title = QLabel("顧客細分模型 (Segmentation)")
        seg_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        seg_layout.addWidget(seg_title)
        
        self.seg_plot = pg.PlotWidget()
        self.seg_plot.showGrid(x=False, y=True, alpha=0.1)
        seg_layout.addWidget(self.seg_plot)
        seg_frame.setLayout(seg_layout)
        
        charts_layout.addWidget(rfm_frame, stretch=1)
        charts_layout.addWidget(seg_frame, stretch=1)
        charts_widget.setLayout(charts_layout)
        
        self.analysis_stack.addWidget(charts_widget) 
        main_layout.addWidget(self.analysis_stack)
        self.setLayout(main_layout)

    def refresh_charts(self):
        """動態重新整理分析圖表"""
        self.rfm_plot.clear()
        self.seg_plot.clear()
        
        if not self.data_manager.has_data:
            self.analysis_stack.setCurrentIndex(0)
            return
            
        self.analysis_stack.setCurrentIndex(1)
        
        # 1. 繪製 RFM 散佈圖
        recency, frequency, monetary = self.data_manager.get_rfm_data()
        spots = []
        for i in range(len(recency)):
            color = '#00FF87' if monetary[i] > 70 else '#00D2FF' if monetary[i] > 30 else '#5A626A'
            spots.append({'pos': (recency[i], frequency[i]), 'size': 10, 'pen': color, 'brush': color})
            
        scatter = pg.ScatterPlotItem()
        scatter.addPoints(spots)
        self.rfm_plot.addItem(scatter)
        
        # 2. 繪製顧客細分圖表
        seg_data = self.data_manager.get_segmentation_data()
        for idx, item in enumerate(seg_data):
            bar = pg.BarGraphItem(x=[idx+1], height=[item["count"]], width=0.4, brush=item["color"])
            self.seg_plot.addItem(bar)
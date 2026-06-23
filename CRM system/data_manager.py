# data_manager.py
import sqlite3
import os
import pandas as pd

class CRMDataManager:
    def __init__(self):
        self.db_path = "crm_system.db"
        self.has_data = False
        
        # 指標預設值
        self.metrics = {"revenue": "$0", "churn_rate": "0.0%", "order_value": "$0.00", "return_rate": "0.0%"}
        
        # 預設趨勢圖表數據
        self.months = list(range(1, 13))
        self.revenue_trend = [0] * 12
        self.retention_trend = [0] * 12
        
        self.opportunities = []
        self.stage_probabilities = {
            "初步洽談": 0.10, "需求分析": 0.30, "方案報價": 0.70, "贏取合約": 1.00, "輸單": 0.00
        }
        
        self.init_database()
        # 啟動時強制清空舊的 SQLite 本地殘留，確保新舊結構完全乾淨安全
        self.clear_all_database_data() 
        self.load_from_database()

    def init_database(self):
        """初始化實體 SQLite 資料庫，建立商機表、客戶表與全新的訂單紀錄表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 商機表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client TEXT NOT NULL,
                amount REAL NOT NULL,
                stage TEXT NOT NULL
            )
        """)
        
        # 建立五大核心維度客戶完整資料表 (移除 total_spend 改由訂單表動態加總)
        cursor.execute("DROP TABLE IF EXISTS customers")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                company TEXT,
                social_id TEXT,
                birthday TEXT,
                gender TEXT,
                location TEXT,
                product_records TEXT,       
                web_tracks TEXT,
                memo TEXT,
                level TEXT NOT NULL
            )
        """)

        # 【新功能】建立訂單紀錄資料表
        cursor.execute("DROP TABLE IF EXISTS orders")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,      -- 綁定客戶 ID
                order_date TEXT NOT NULL,         -- 購買日期 (YYYY-MM-DD)
                product_name TEXT NOT NULL,       -- 購買商品名稱
                amount REAL NOT NULL,             -- 訂單金額
                FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
            )
        """)
        conn.commit()
        conn.close()

    def clear_all_database_data(self):
        """清空實體資料庫內的所有數據"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM opportunities")
        cursor.execute("DELETE FROM customers")
        cursor.execute("DELETE FROM orders")
        conn.commit()
        conn.close()

    def load_from_database(self):
        """從 SQLite 資料庫中載入商機與訂單加總營收數據"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 從商機表載入
        cursor.execute("SELECT id, client, amount, stage FROM opportunities")
        rows = cursor.fetchall()
        
        # 計算實質來自訂單表的總營收
        cursor.execute("SELECT SUM(amount), COUNT(*) FROM orders")
        order_row = cursor.fetchone()
        order_revenue = order_row[0] if order_row[0] else 0
        order_count = order_row[1] if order_row[1] else 0
        conn.close()
        
        self.opportunities = []
        for row in rows:
            opp = {"id": row[0], "client": row[1], "amount": row[2], "stage": row[3]}
            self.opportunities.append(opp)
                
        if order_count > 0 or len(self.opportunities) > 0:
            self.has_data = True
            avg_order = order_revenue / order_count if order_count > 0 else 0
            self.metrics = {
                "revenue": f"${order_revenue:,.0f}",
                "churn_rate": "1.5%", 
                "order_value": f"${avg_order:,.2f}",
                "return_rate": "2.3%"
            }
            self.revenue_trend = [0] * 11 + [order_revenue / 1000000] 
            self.retention_trend = [0] * 11 + [85] 
        else:
            self.has_data = False
            self.metrics = {"revenue": "$0", "churn_rate": "0.0%", "order_value": "$0.00", "return_rate": "0.0%"}
            self.revenue_trend = [0] * 12
            self.retention_trend = [0] * 12

    def add_opportunity(self, client, amount, stage):
        if not client or amount <= 0: return False
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO opportunities (client, amount, stage) VALUES (?, ?, ?)", (client, amount, stage))
        conn.commit()
        conn.close()
        self.load_from_database()
        return True

    def get_forecasted_revenue(self):
        total_forecast = 0
        for opp in self.opportunities:
            prob = self.stage_probabilities.get(opp["stage"], 0)
            total_forecast += opp["amount"] * prob
        return total_forecast

    # ==========================================
    # 👥 客戶與訂單關聯 CRUD 核心大腦
    # ==========================================
    def add_customer(self, data_dict):
        """新增客戶資料 (C)"""
        if not data_dict.get("name"): return False
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO customers (name, phone, email, company, social_id, birthday, gender, location, product_records, web_tracks, memo, level)
            VALUES (:name, :phone, :email, :company, :social_id, :birthday, :gender, :location, :product_records, :web_tracks, :memo, :level)
        """, data_dict)
        conn.commit()
        conn.close()
        return True

    def update_customer(self, data_dict):
        """修改客戶資料 (U)"""
        if not data_dict.get("id") or not data_dict.get("name"): return False
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE customers SET 
                name=:name, phone=:phone, email=:email, company=:company, social_id=:social_id,
                birthday=:birthday, gender=:gender, location=:location, 
                product_records=:product_records, web_tracks=:web_tracks, memo=:memo, level=:level
            WHERE id=:id
        """, data_dict)
        conn.commit()
        conn.close()
        return True

    def delete_customer(self, customer_id):
        """刪除客戶資料 (D)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
            cursor.execute("DELETE FROM orders WHERE customer_id = ?", (customer_id,))
            conn.commit()
            conn.close()
            self.load_from_database()
            return True
        except:
            return False

    def get_all_customers(self, search_keyword=""):
        """【進階 SQL JOIN】撈取客戶資料，並動態向訂單表加總累積消費金額 (R)"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row 
        cursor = conn.cursor()
        
        # 使用 LEFT JOIN 與 SUM() 函數自動計算每個客群的總花費
        sql = """
            SELECT c.*, IFNULL(SUM(o.amount), 0) as total_spend 
            FROM customers c
            LEFT JOIN orders o ON c.id = o.customer_id
        """
        if search_keyword:
            sql += " WHERE c.name LIKE ? OR c.phone LIKE ? OR c.company LIKE ? "
            sql += " GROUP BY c.id"
            cursor.execute(sql, (f"%{search_keyword}%", f"%{search_keyword}%", f"%{search_keyword}%"))
        else:
            sql += " GROUP BY c.id"
            cursor.execute(sql)
            
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    # ------------------------------------------
    # 🛒 【全新加入】訂單資料庫增刪查改控制
    # ------------------------------------------
    def add_order(self, customer_id, product_name, amount, order_date):
        """為特定客戶新增一筆真實訂單紀錄"""
        if amount <= 0 or not product_name: return False
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO orders (customer_id, product_name, amount, order_date)
            VALUES (?, ?, ?, ?)
        """, (customer_id, product_name, amount, order_date))
        conn.commit()
        conn.close()
        self.load_from_database() # 重新整理全局指標
        return True

    def get_customer_orders(self, customer_id):
        """查詢特定客戶的所有訂單明細"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE customer_id = ? ORDER BY order_date DESC", (customer_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    # ==========================================
    # Excel 雙向對接導出大腦 (同步加入訂單關聯)
    # ==========================================
    def export_to_excel(self, file_path):
        try:
            customers = self.get_all_customers()
            df = pd.DataFrame(customers)
            rename_dict = {
                "name": "客戶姓名", "phone": "聯絡電話", "email": "電子郵件", 
                "company": "所屬公司", "social_id": "社群帳號", "birthday": "客戶生日", 
                "gender": "客戶性別", "location": "居住地區", "total_spend": "累積消費金額", 
                "product_records": "購買商品紀錄", "web_tracks": "線上數位足跡", 
                "memo": "溝通與服務紀錄", "level": "客戶分群等級"
            }
            df = df.rename(columns=rename_dict)
            df.to_excel(file_path, index=False, engine='openpyxl')
            return True
        except:
            return False

    def import_from_excel(self, file_path):
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            reverse_rename = {
                "客戶姓名": "name", "聯絡電話": "phone", "電子郵件": "email", 
                "所屬公司": "company", "社群帳號": "social_id", "客戶生日": "birthday", 
                "客戶性別": "gender", "居住地區": "location",
                "購買商品紀錄": "product_records", "線上數位足跡": "web_tracks", 
                "溝通與服務紀錄": "memo", "客戶分群等級": "level"
            }
            df = df.rename(columns=reverse_rename)
            if "name" not in df.columns: return False
            
            # 過濾掉非資料庫表格實體欄位
            if "累積消費金額" in df.columns: df = df.drop(columns=["累積消費金額"])
            if "total_spend" in df.columns: df = df.drop(columns=["total_spend"])
                
            conn = sqlite3.connect(self.db_path)
            df.to_sql("customers", conn, if_exists="append", index=False)
            conn.close()
            self.load_from_database()
            return True
        except:
            return False
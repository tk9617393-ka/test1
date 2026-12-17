import sqlite3                                  # 載入內建 SQLite3 資料庫模組 (加分題 1)
import pandas as pd                             # 載入 Pandas (用來把表格寫進資料庫與讀 SQL 結果)
import matplotlib.pyplot as plt                 # 載入基礎繪圖工具
import seaborn as sns                           # 載入高質感統計繪圖工具 (Week 8) 統計圖
import plotly.express as px                     # 載入互動式網頁圖表工具 (加分題 3)


class DataAnalyzer:                             # 定義「儲存、資料庫分析與畫圖」工具箱
    def __init__(self, db_name="warehouse.db"):
        self.db_name = db_name                  # 設定 SQLite 資料庫檔案名稱
        sns.set_theme(style="whitegrid")        # 套用 Seaborn 白底格線風格 (注意：一定要寫在設定字體之前！)
        plt.rcParams["font.sans-serif"] = [     # 設定中文字體，防止圖表中文變成方塊亂碼
            "Microsoft JhengHei", "PingFang TC", "Heiti TC", "SimHei", "Arial Unicode MS"
        ]
        plt.rcParams["axes.unicode_minus"] = False  # 讓負號可以正常顯示

    def save_to_files(self, df):                # 函式 1：存成基本規定要求的 CSV 與 JSON
        df.to_csv("cleaned_books.csv", index=False, encoding="utf-8-sig")  # utf-8-sig 確保 Excel 開中文不亂碼
        df.to_json("cleaned_books.json", orient="records", force_ascii=False, indent=2)  # indent=2 排版整齊
        print("-> 已匯出檔案：cleaned_books.csv 與 cleaned_books.json")

    def save_and_query_sqlite(self, df):        # 函式 2：SQLite3 資料庫儲存與 SQL 統計查詢
        conn = sqlite3.connect(self.db_name)    # 連線到資料庫 (檔案不存在會自動新建 warehouse.db)
        df.to_sql("books_table", conn, if_exists="replace", index=False)   # 把整張表格寫進 books_table

        # 撰寫標準 SQL 查詢語法：依星等分組 (GROUP BY)，計算數量、平均價、最高價
        sql = """
        SELECT
            rating AS 星等,
            COUNT(*) AS 書籍數量,
            ROUND(AVG(price_twd), 1) AS 平均台幣價格,
            MAX(price_twd) AS 最高價格
        FROM books_table
        GROUP BY rating
        ORDER BY rating ASC;
        """
        summary_df = pd.read_sql_query(sql, conn)   # 執行 SQL 並直接把結果轉成 Pandas 表格
        conn.close()                            # 養成好習慣：用完資料庫記得關閉連線

        print("\n=== SQLite3 SQL 查詢分析結果 ===")
        print(summary_df.to_string(index=False))    # 在終端機印出整齊的統計表
        return summary_df                       # 回傳統計表給畫圖函式使用

    def plot_charts(self, summary_df, full_df): # 函式 3：畫靜態 PNG 圖 + 互動式 HTML 圖
        # 先幫星等加上「星」字標籤 (1 -> "1星")，圖表比較好讀
        plot_df = summary_df.copy()
        plot_df["星等標籤"] = plot_df["星等"].astype(str) + "星"

        # --- (A) 靜態雙子圖：適合直接貼進 Word 書面報告 ---
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))   # 開一張 1 橫排、左右 2 格的畫布

        # 左圖：用 Seaborn 畫各星等平均價格長條圖
        sns.barplot(data=plot_df, x="星等標籤", y="平均台幣價格", color="#4C72B0", ax=axes[0])
        axes[0].set_title("各星等書籍平均售價 (台幣)")
        axes[0].set_xlabel("書籍星等")
        axes[0].set_ylabel("平均價格 (TWD)")

        # 右圖：用 Matplotlib 畫高價位 vs 平價位圓餅圖
        tier_counts = full_df["price_tier"].value_counts()
        axes[1].pie(tier_counts, labels=tier_counts.index, autopct="%1.1f%%", colors=["#55A868", "#C44E52"])
        axes[1].set_title("書籍價位帶分佈比例")

        plt.tight_layout()                      # 自動調整兩張圖的間距避免文字重疊
        plt.savefig("analysis_chart.png", dpi=150)  # 存成高畫質圖片檔
        plt.close()                             # 關閉畫布釋放記憶體
        print("-> 已產生靜態報告圖表：analysis_chart.png")

        # --- (B) 互動式網頁圖：拿「加分題 3」互動視覺化用！ ---
        fig_interactive = px.bar(
            plot_df,
            x="星等標籤",
            y="平均台幣價格",
            hover_data=["書籍數量", "最高價格"],    # 滑鼠移到長條上會自動跳出這兩個詳細數字
            title="各星等書籍售價互動分析圖 (滑鼠移到柱狀上看詳情)"
        )
        fig_interactive.write_html("interactive_chart.html")  # 存成獨立網頁檔
        print("-> 已產生互動視覺化圖表：interactive_chart.html")
from fetcher import DataFetcher               # 從 fetcher.py 叫出採買員工具箱
from processor import DataProcessor           # 從 processor.py 叫出清洗員工具箱
from analyzer import DataAnalyzer             # 從 analyzer.py 叫出分析畫圖員工具箱


def main():                                     # 定義主流程函式
    print("=== 大數據倉儲期末專題系統啟動 ===")
    print("【測試】我現在在 test-branch 分支上！")

    # 第一步：抓資料
    fetcher = DataFetcher()                     # 實體化工具箱 (把採買員叫上班)
    raw_books = fetcher.fetch_books()           # 抓資料集 1：網路書店
    raw_rates = fetcher.fetch_exchange_rate()   # 抓資料集 2：公開匯率

    # 第二步：清洗與合併
    processor = DataProcessor()                 # 把清洗員叫上班
    clean_df = processor.clean_and_merge(raw_books, raw_rates)
    print(f"-> 資料清洗完成，共計 {len(clean_df)} 筆有效資料。")

    # 第三步：存檔、SQLite 查詢、畫圖
    analyzer = DataAnalyzer()                   # 把分析畫圖員叫上班
    analyzer.save_to_files(clean_df)            # 存成 CSV 與 JSON
    summary_df = analyzer.save_and_query_sqlite(clean_df)  # 存進 SQLite 並做 SQL 分組統計
    analyzer.plot_charts(summary_df, clean_df)  # 產生靜態 PNG 與互動 HTML 圖表

    print("=== 全部流程執行完畢！ ===")


if __name__ == "__main__":                      # 專題強制規定：程式啟動總開關
    main()                                      # 當直接執行 main.py 時，啟動上面的 main() 流程
import re                                       # 載入正規表達式模組 (用來把數字以外的符號清掉)
import pandas as pd                             # 載入資料清洗神器 Pandas


class DataProcessor:                            # 定義「資料清洗與合併」工具箱
    def clean_and_merge(self, books_data, rate_data):
        df_books = pd.DataFrame(books_data)     # 把書本清單轉成 Pandas 表格 (像 Excel)
        df_rates = pd.DataFrame(rate_data)      # 把匯率清單轉成 Pandas 表格

        # 1. 處理缺失值與重複值 (符合專題 Pandas 清理規定)
        df_books = df_books.dropna().drop_duplicates(subset=["title"]).copy()

        # 2. 用 lambda + re 清掉錢字號(£)只保留數字與小數點，再轉成小數 float
        df_books["price_gbp"] = df_books["price_raw"].apply(
            lambda x: float(re.sub(r"[^\d.]", "", str(x)))     # [^\d.] 代表「數字與小數點以外的全部刪除」
        )

        # 3. 把英文星等翻譯成數字，之後才能算平均數
        star_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
        df_books["rating"] = df_books["rating_word"].map(star_map).fillna(0).astype(int)

        # 4. 合併兩個不同來源的資料表 (就像 Excel 的 VLOOKUP，用共同欄位 currency 對齊)
        df_merged = pd.merge(df_books, df_rates, on="currency", how="left")

        # 5. 算出台幣價格 (英鎊 × 匯率)，四捨五入到整數
        df_merged["price_twd"] = (df_merged["price_gbp"] * df_merged["rate_to_twd"]).round(0)

        # 6. 再用一次 lambda，幫每本書貼上「高價位 / 平價位」分類標籤
        df_merged["price_tier"] = df_merged["price_twd"].apply(
            lambda p: "高價位(1500以上)" if p >= 1500 else "平價位(未滿1500)"
        )

        # 7. 篩選價格大於 0 的合理資料，只保留我們要的 5 個乾淨欄位
        df_clean = df_merged[df_merged["price_twd"] > 0][
            ["title", "rating", "price_gbp", "price_twd", "price_tier"]
        ]
        return df_clean                         # 把乾淨表格交給下一站
import os                                       # 檢查電腦裡有沒有舊指紋檔
import time                                     # 讓爬蟲禮貌性停頓，避免太快被鎖
import hashlib                                  # 計算資料的 MD5 指紋 (拿加分題：自動化更新偵測)
import requests                                 # 發送網路請求抓取網頁與 API
from bs4 import BeautifulSoup                   # 解析 HTML 網頁原始碼


class DataFetcher:                              # 定義「資料擷取」工具箱 (符合專題 class 規定)
    def __init__(self):                         # 工具箱初始化：先存好兩個資料來源的網址
        self.book_url = "https://books.toscrape.com/"          # 資料集 1：練習用網路書店
        self.rate_url = "https://open.er-api.com/v6/latest/GBP" # 資料集 2：公開即時匯率 API
        self.headers = {                        # 偽裝成一般 Chrome 瀏覽器，減少被網站擋掉
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
        self.hash_file = "last_hash.txt"        # 用來記住上次抓到網頁指紋的小檔案

    def check_update(self, raw_bytes):          # 函式：用 MD5 檢查網頁有沒有更新 (Week 11 技術)
        new_hash = hashlib.md5(raw_bytes).hexdigest()          # 算出這次抓到內容的 32 碼指紋
        old_hash = ""                           # 預設上次指紋為空
        if os.path.exists(self.hash_file):      # 如果之前跑過、硬碟裡有舊指紋檔
            with open(self.hash_file, "r", encoding="utf-8") as f:
                old_hash = f.read().strip()     # 讀出上次記錄的指紋

        if new_hash != old_hash:                # 比對新舊指紋：不一樣代表資料有變動
            with open(self.hash_file, "w", encoding="utf-8") as f:
                f.write(new_hash)               # 把新指紋存起來供下次比對
            print("-> [更新偵測] 發現新資料或首次執行，已更新 MD5 指紋檔！")
        else:
            print("-> [更新偵測] 網站資料與上次完全相同，無異動。")

    def fetch_books(self):                      # 函式 1：爬取網路書店書籍資料
        print("[1/2] 正在爬取網路書店資料...")
        books = []                              # 準備一個空清單，等一下裝每本書的資料
        try:                                    # 防呆機制：萬一網路斷線才不會當機
            time.sleep(1)                       # 爬蟲禮貌：先等 1 秒再發送請求
            resp = requests.get(self.book_url, headers=self.headers, timeout=10)
            resp.encoding = "utf-8"             # 指定 UTF-8 編碼，防止英鎊符號變亂碼
            self.check_update(resp.content)     # 呼叫上面的函式做 MD5 更新檢查

            soup = BeautifulSoup(resp.text, "html.parser")     # 把網頁文字轉成可搜尋的樹狀結構
            for item in soup.select("article.product_pod"):    # 找出網頁上每一格商品卡片
                title = item.select_one("h3 a")["title"]       # 取出書名 (存在 title 屬性裡)
                price_raw = item.select_one("p.price_color").text.strip()   # 取出價格文字 (如 £51.77)
                rating_word = item.select_one("p.star-rating")["class"][1]  # 取出星等英文 (如 Three)
                books.append({                  # 把這本書整理成字典，塞進清單裡
                    "title": title,
                    "price_raw": price_raw,
                    "rating_word": rating_word,
                    "currency": "GBP"           # 標記幣別為英鎊，等一下拿來跟匯率表合併
                })
        except Exception as e:                  # 如果真的連不上網路，改用備用資料讓程式繼續跑
            print(f"連線異常 ({e})，改用備用資料")
            books = [
                {"title": "Python Data Science", "price_raw": "£45.00", "rating_word": "Five", "currency": "GBP"},
                {"title": "Big Data Warehouse", "price_raw": "£30.50", "rating_word": "Four", "currency": "GBP"},
            ]
        return books                            # 把裝滿書的清單交出去

    def fetch_exchange_rate(self):              # 函式 2：抓取公開匯率 JSON API
        print("[2/2] 正在取得英鎊對台幣即時匯率...")
        try:
            resp = requests.get(self.rate_url, timeout=10).json()  # 直接把回傳的 JSON 轉成字典
            twd_rate = resp["rates"]["TWD"]     # 從字典裡挖出台幣匯率數字
        except Exception:
            twd_rate = 41.5                     # 斷線時的預設匯率
        return [{"currency": "GBP", "rate_to_twd": round(twd_rate, 2)}]  # 回傳匯率清單
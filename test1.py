import time
from selenium import webdriver

# 只需要這一行，新版 Selenium 會自動處理驅動程式
driver = webdriver.Chrome()

try:
    driver.get("https://www.google.com")
    # 暫停 5 秒，方便觀察瀏覽器畫面
    time.sleep(5)
    # 顯示瀏覽器版本與支援能力等資訊
    print(driver.capabilities)
finally:
    driver.quit()

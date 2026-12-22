from selenium import webdriver
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import pandas as pd

driver = webdriver.Chrome()
url = "https://goodinfo.tw/tw2/StockList.asp?SHEET=%E5%B9%B4%E7%8D%B2%E5%88%A9%E8%83%BD%E5%8A%9B&MARKET_CAT=%E7%86%B1%E9%96%80%E6%8E%92%E8%A1%8C&INDUSTRY_CAT=%E5%B9%B4%E5%BA%A6EPS%E6%9C%80%E9%AB%98"
driver.get(url)
wait = WebDriverWait(driver, 120)
first_dropdown = wait.until(EC.element_to_be_clickable((By.ID, 'selSHEET')))
first_dropdown.click()
Select(first_dropdown).select_by_visible_text('獲利能力–近12季一覽 (近四季)')

time.sleep(15)

second_dropdown = wait.until(EC.presence_of_element_located((By.ID, "selSHEET2")))
second_dropdown = Select(second_dropdown)
second_dropdown.select_by_visible_text("EPS(元)")

time.sleep(15)

ranges = ["1~300", "301~600", "601~900", "901~1200", "1201~1500", "1501~1800", "1801~1872"]
all_data = []
for r in ranges:
    range_dropdown = Select(wait.until(EC.presence_of_element_located((By.ID, 'selRANK'))))
    range_dropdown.select_by_visible_text(r)
    print(f"Processing range: {r}")
    time.sleep(15)
    
    wait.until(EC.presence_of_element_located((By.ID, 'tblStockList')))
    eps_table = driver.find_element(By.ID, 'tblStockList')
    rows = eps_table.find_elements(By.TAG_NAME, 'tr')
    
    for row in rows[1:]: 
        columns = row.find_elements(By.TAG_NAME, 'td')
        if len(columns) >= 17:
            row_data = {
                'Rank': columns[0].text.strip(),
                '23Q1 EPS': columns[10].text.strip(),
                '23Q2 EPS': columns[11].text.strip(),
                '23Q3 EPS': columns[12].text.strip(),
                '23Q4 EPS': columns[13].text.strip(),
                '24Q1 EPS': columns[14].text.strip(),
                '24Q2 EPS': columns[15].text.strip(),
                '24Q3 EPS': columns[16].text.strip()
            }
            all_data.append(row_data)
    
df = pd.DataFrame(all_data)
df.to_csv('eps_data.csv', index=False, encoding='utf-8-sig')
print(df)
input("Press Enter to close the browser...")
driver.quit()
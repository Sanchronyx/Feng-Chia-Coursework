from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd

# Path to your WebDriver (replace with your path)
driver_path = "path/to/chromedriver"

# URL of the target webpage
url = "https://goodinfo.tw/tw2/StockList.asp?RPT_TIME=&MARKET_CAT=%E7%86%B1%E9%96%80%E6%8E%92%E8%A1%8C&INDUSTRY_CAT=%E5%96%AE%E5%AD%A3EPS%E6%9C%80%E9%AB%98%40%40%E6%AF%8F%E8%82%A1%E7%A8%85%E5%BE%8C%E7%9B%88%E9%A4%98+%28EPS%29%40%40%E5%96%AE%E5%AD%A3EPS%E6%9C%80%E9%AB%98"

# Set up the Selenium WebDriver
driver = webdriver.Chrome(executable_path=driver_path)
driver.get(url)

try:
    # Wait for the #divStockList to load
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "divStockList"))
    )
    
    # Extract the table from #divStockList
    table = driver.find_element(By.ID, "divStockList")
    rows = table.find_elements(By.TAG_NAME, "tr")

    # Parse the table rows
    data = []
    for row in rows[1:]:  # Skip the header row
        columns = row.find_elements(By.TAG_NAME, "td")
        if len(columns) >= 3:
            stock_code = columns[0].text.strip()
            stock_name = columns[1].text.strip()
            eps = columns[2].text.strip()
            data.append([stock_code, stock_name, eps])

    # Save the data to a CSV file
    df = pd.DataFrame(data, columns=["Stock Code", "Stock Name", "EPS"])
    df.to_csv("EPS.csv", index=False, encoding="utf-8")
    print("EPS data has been successfully saved to EPS.csv.")

except Exception as e:
    print("Error:", e)

finally:
    # Close the WebDriver
    driver.quit()

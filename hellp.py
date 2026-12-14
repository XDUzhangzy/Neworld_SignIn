import os

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


username = os.environ.get("USERNAME")
password = os.environ.get("PASSWORD")

if not username or not password:
    raise RuntimeError("USERNAME 或 PASSWORD 未配置，请检查 GitHub Actions Secrets。")

options = Options()
options.add_argument("--headless")
options.add_argument("--no-sandbox")
options.add_argument("--disable-gpu")
options.add_argument("--window-size=1420,1080")

# Selenium Manager 自动寻找/管理匹配的 ChromeDriver
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 20)

try:
    driver.get("https://neworld.tv/auth/login")

    wait.until(EC.visibility_of_element_located((By.ID, "email"))).send_keys(username)
    driver.find_element(By.ID, "passwd").send_keys(password)
    driver.find_element(By.ID, "login").click()

    wait.until(EC.element_to_be_clickable((By.ID, "checkin"))).click()
finally:
    driver.quit()

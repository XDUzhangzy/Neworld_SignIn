from selenium import webdriver
import time
import json
import os
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# 虚拟出Chrome界面
chrome_options = Options()
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--window-size=1420,1080')
chrome_options.add_argument('--headless')
chrome_options.add_argument('--disable-gpu')

# action linux服务器驱动地址
# 不再指定仓库内的旧 chromedriver，让 Selenium Manager 自动匹配当前 Chrome 版本
driver = webdriver.Chrome(options=chrome_options)  # Chrome浏览器

# driver = webdriver.Chrome(options=chrome_options)  # Selenium Manager 自动管理驱动

# windows 系统驱动路径
# Windows 本地运行时也可以使用 Selenium Manager 自动管理驱动


# 环境变量中读取数据，包含账号密码，和登陆页面测试
u = os.environ.get("USERNAME")
p = os.environ.get("PASSWORD")

if not u or not p:
    raise RuntimeError(
        "USERNAME 或 PASSWORD 未设置，请检查 GitHub Actions Secrets。"
    )

try:
    driver.get("https://neworld.tv/auth/login")

    # 获取cookies
    time.sleep(5)

    # 账号密码登录版本
    email_input = WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.ID, 'email'))
    )
    email_input.clear()
    email_input.send_keys(u)

    password_input = driver.find_element(By.ID, "passwd")
    password_input.clear()
    password_input.send_keys(p)

    time.sleep(1)
    driver.find_element(By.ID, "login").click()

    driver.refresh()  # 刷新页面

    driver.refresh()  # 刷新页面

    # time.sleep(5)

    # buttons = driver.find_element(By.XPATH, "//button[@id='checkin']")
    # print('buttons', buttons)

    checkin_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.ID, "checkin"))
    )
    checkin_button.click()  # 点击元素

finally:
    driver.quit()

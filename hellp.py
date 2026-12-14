from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import os


# 虚拟出Chrome界面
chrome_options = Options()
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--window-size=1420,1080')
chrome_options.add_argument('--headless')
chrome_options.add_argument('--disable-gpu')

# action  linux服务器驱动地址
service = Service(
    executable_path='/home/runner/work/Neworld_SignIn/Neworld_SignIn/driver/chromedriver'
)
driver = webdriver.Chrome(service=service, options=chrome_options)  # Chrome浏览器

# driver = webdriver.Chrome(options=chrome_options)  # 使用 Selenium Manager 自动管理驱动

# windows 系统驱动路径
# service = Service(executable_path=r'D:\Downloads\chromedriver_win32\chromedriver.exe')
# driver = webdriver.Chrome(service=service, options=chrome_options)


# 环境变量中读取数据，包含账号密码，和登陆页面测试
u = os.environ.get("USERNAME")
p = os.environ.get("PASSWORD")

if not u or not p:
    raise RuntimeError("USERNAME 或 PASSWORD 未设置，请检查 GitHub Actions Secrets。")

# 不要打印账号密码，避免凭据暴露在 GitHub Actions 日志中
driver.get("https://neworld.tv/auth/login")

# 获取cookies
time.sleep(5)

# 账号密码登录版本
driver.find_element(By.ID, 'email').clear()
driver.find_element(By.ID, "email").send_keys(u)

driver.find_element(By.ID, 'passwd').clear()
driver.find_element(By.ID, "passwd").send_keys(p)

time.sleep(1)
driver.find_element(By.ID, "login").click()

driver.refresh()  # 刷新页面

driver.refresh()  # 刷新页面

# time.sleep(5)

# buttons = driver.find_element(By.XPATH, "//button[@id='checkin']")
# print('buttons', buttons)

WebDriverWait(driver, 20).until(
    EC.element_to_be_clickable((By.ID, "checkin"))
).click()  # 点击元素

driver.quit()

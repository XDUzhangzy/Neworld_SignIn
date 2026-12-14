from selenium import webdriver
import time
import json
import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# 虚拟出Chrome界面
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--window-size=1420,1080')
chrome_options.add_argument('--headless')
chrome_options.add_argument('--disable-gpu')

# action linux服务器驱动地址
# 不指定仓库里的 chromedriver；由 Selenium Manager 匹配当前 Chrome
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

wait = WebDriverWait(driver, 20)

try:
    driver.get("https://neworld.tv/auth/login")

    # 获取cookies
    time.sleep(5)

    # 账号密码登录版本
    email_input = wait.until(
        EC.visibility_of_element_located((By.ID, 'email'))
    )
    email_input.clear()
    email_input.send_keys(u)

    password_input = wait.until(
        EC.visibility_of_element_located((By.ID, 'passwd'))
    )
    password_input.clear()
    password_input.send_keys(p)

    time.sleep(1)

    # 登录按钮：优先尝试旧 id，再尝试标准 submit 按钮
    login_buttons = driver.find_elements(By.ID, "login")

    if not login_buttons:
        login_buttons = driver.find_elements(
            By.CSS_SELECTOR,
            "button[type='submit'], input[type='submit']"
        )

    # 如果仍没找到，尝试常见登录按钮文字
    if not login_buttons:
        for button in driver.find_elements(By.TAG_NAME, "button"):
            button_text = button.text.strip().lower()
            if button_text in ("登录", "登入", "login", "sign in"):
                login_buttons.append(button)
                break

    if not login_buttons:
        # 只输出页面和按钮元数据用于排查，不输出表单值或凭据
        print("未找到登录按钮。")
        print("当前页面：", driver.current_url)
        print("页面标题：", driver.title)
        print(
            "按钮信息：",
            json.dumps(
                [
                    {
                        "text": button.text.strip(),
                        "id": button.get_attribute("id"),
                        "type": button.get_attribute("type"),
                        "name": button.get_attribute("name"),
                    }
                    for button in driver.find_elements(By.TAG_NAME, "button")
                ],
                ensure_ascii=False,
            ),
        )
        raise RuntimeError("登录按钮定位失败，请根据按钮信息更新选择器。")

    wait.until(EC.element_to_be_clickable(login_buttons[0])).click()

    # 等待登录请求完成
    time.sleep(3)

    driver.refresh()  # 刷新页面

    driver.refresh()  # 刷新页面

    # time.sleep(5)

    # buttons = driver.find_element(By.XPATH, "//button[@id='checkin']")
    # print('buttons', buttons)

    checkin_button = wait.until(
        EC.element_to_be_clickable((By.ID, "checkin"))
    )
    checkin_button.click()  # 点击元素

    print("已点击签到按钮。")

finally:
    driver.quit()

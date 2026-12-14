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
# 不指定仓库内的旧 chromedriver，由 Selenium Manager 匹配当前 Chrome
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
    # 打开实际使用的用户界面；未登录时网站可能会跳转到登录页
    driver.get("https://neworld.cloud/user")
    time.sleep(5)

    # 账号密码登录版本
    email_inputs = driver.find_elements(By.ID, "email")
    password_inputs = driver.find_elements(By.ID, "passwd")

    if email_inputs and password_inputs:
        email_input = wait.until(
            EC.visibility_of_element_located((By.ID, "email"))
        )
        email_input.clear()
        email_input.send_keys(u)

        password_input = wait.until(
            EC.visibility_of_element_located((By.ID, "passwd"))
        )
        password_input.clear()
        password_input.send_keys(p)

        time.sleep(1)

        # 登录按钮：优先尝试旧 id，再尝试标准 submit 按钮和常见按钮文字
        login_buttons = driver.find_elements(By.ID, "login")

        if not login_buttons:
            login_buttons = driver.find_elements(
                By.CSS_SELECTOR,
                "button[type='submit'], input[type='submit']"
            )

        if not login_buttons:
            for button in driver.find_elements(By.TAG_NAME, "button"):
                button_text = button.text.strip().lower()
                if button_text in ("登录", "登入", "login", "sign in"):
                    login_buttons.append(button)
                    break

        if not login_buttons:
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
                        }
                        for button in driver.find_elements(By.TAG_NAME, "button")
                    ],
                    ensure_ascii=False,
                ),
            )
            raise RuntimeError("登录按钮定位失败，请检查页面结构。")

        wait.until(EC.element_to_be_clickable(login_buttons[0])).click()
        time.sleep(5)

    # 刷新页面，保持原脚本的刷新流程
    driver.refresh()  # 刷新页面

    driver.refresh()  # 刷新页面

    # time.sleep(5)
    time.sleep(5)

    # buttons = driver.find_element(By.XPATH, "//button[@id='check-in']")
    # print('buttons', buttons)

    # 输出页面和按钮元数据用于排查；不输出账号、密码或表单内容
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
                    "displayed": button.is_displayed(),
                }
                for button in driver.find_elements(By.TAG_NAME, "button")
            ],
            ensure_ascii=False,
        ),
    )

    # 如果页面显示已签到状态，就正常结束，避免重复操作
    done_buttons = [
        button
        for button in driver.find_elements(By.ID, "check-in-done")
        if button.is_displayed()
    ]

    if done_buttons:
        print("页面显示已签到状态，本次无需重复签到。")
    else:
        # 未签到时使用页面实际的按钮 id：check-in
        checkin_button = wait.until(
            EC.element_to_be_clickable((By.ID, "check-in"))
        )
        checkin_button.click()  # 点击元素

        # 等待页面更新为已签到状态
        wait.until(
            lambda current_driver: any(
                button.is_displayed()
                for button in current_driver.find_elements(By.ID, "check-in-done")
            )
        )
        print("签到完成，页面已显示已签到状态。")

finally:
    driver.quit()

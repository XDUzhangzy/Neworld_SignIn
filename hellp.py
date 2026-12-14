import os
from urllib.parse import urlsplit

from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def checkin_state(driver):
    # 页面可能同时保留两个按钮，只有可见的按钮才代表当前状态。
    for button in driver.find_elements(By.ID, "check-in-done"):
        if button.is_displayed():
            return "done"
    for button in driver.find_elements(By.ID, "check-in"):
        if button.is_displayed() and button.is_enabled():
            return button
    return False


def login_button(driver):
    for selector in ("#login", "button[type='submit'], input[type='submit']", "button"):
        for button in driver.find_elements(By.CSS_SELECTOR, selector):
            if not button.is_displayed() or not button.is_enabled():
                continue
            if selector != "button" or button.text.strip().lower() in ("登录", "登入", "login", "sign in"):
                return button
    return False


def check_login_site(driver):
    # 只向用户指定的网站或已确认的跳转域名提交凭据。
    url = urlsplit(driver.current_url)
    if (url.scheme != "https" or url.hostname not in ("neworld.cloud", "neworld.tv")
            or url.port not in (None, 443)):
        raise RuntimeError("登录页地址异常，已停止填写账号和密码。")


def main():
    # 在启动 Chrome 前检查 GitHub Actions Secrets，不输出凭据。
    u = os.environ.get("USERNAME")
    p = os.environ.get("PASSWORD")
    if not u or not p:
        raise RuntimeError("USERNAME 或 PASSWORD 未设置，请检查 GitHub Actions Secrets。")

    # 虚拟出 Chrome 界面，Linux 和 Windows 均由 Selenium Manager 匹配驱动。
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--window-size=1420,1080')
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--disable-gpu')
    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 20, ignored_exceptions=(StaleElementReferenceException,))

    try:
        stage = "打开用户中心"
        driver.get("https://neworld.cloud/user")

        # 未登录时会跳到登录页；已有会话时直接进入用户中心。
        stage = "等待登录表单或签到按钮"
        email = EC.visibility_of_element_located((By.ID, "email"))
        password = EC.visibility_of_element_located((By.ID, "passwd"))
        state = wait.until(
            lambda d: checkin_state(d) or (email(d) and password(d) and "login")
        )
        if state == "login":
            stage = "填写登录表单"
            check_login_site(driver)
            email_input = wait.until(email)
            email_input.clear()
            check_login_site(driver)
            email_input.send_keys(u)
            password_input = wait.until(password)
            password_input.clear()
            check_login_site(driver)
            password_input.send_keys(p)
            stage = "等待登录按钮"
            button = wait.until(login_button)
            check_login_site(driver)
            button.click()

            # 确认登录完成再刷新，避免中断登录跳转。
            stage = "登录后等待用户中心"
            wait.until(checkin_state)

        # 保留两次刷新，每次都等页面显示签到状态。
        for i in range(2):
            stage = f"第 {i + 1} 次刷新后等待签到状态"
            driver.refresh()
            state = wait.until(checkin_state)

        if state == "done":
            print("页面显示已签到状态，本次无需重复签到。")
            return

        # 只点击一次，即使结果超时也不重复提交。
        stage = "点击签到按钮"
        state.click()
        stage = "等待签到结果（已点击，尚未确认）"
        wait.until(lambda d: checkin_state(d) == "done")
        print("签到完成，页面已显示已签到状态。")

    except TimeoutException as exc:
        # 不记录完整 URL、表单或页面文本，避免日志泄露个人信息。
        host = urlsplit(driver.current_url).hostname
        raise RuntimeError(f"{stage}超时，当前站点：{host}。") from exc
    finally:
        driver.quit()


if __name__ == "__main__":
    main()

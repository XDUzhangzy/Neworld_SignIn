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
        if button.is_displayed():
            return button
    return False


def reward_options(driver):
    # 在签到按钮所在的奖励区查找选项，避免误点说明文字和已签到提示。
    button = checkin_state(driver)
    if not button or button == "done":
        return button
    panels = button.find_elements(
        By.XPATH,
        "./ancestor::*[.//*[normalize-space(.)='领取流量'] "
        "and .//*[normalize-space(.)='领取时长']][1]",
    )
    if not panels:
        return False

    choices = {}
    for name in ("领取流量", "领取时长"):
        matches = panels[0].find_elements(
            By.XPATH,
            f".//*[normalize-space(.)='{name}' and not(*[normalize-space(.)='{name}'])]",
        )
        visible = [item for item in matches if item.is_displayed()]
        if len(visible) != 1:
            return False
        controls = visible[0].find_elements(
            By.XPATH,
            "./ancestor-or-self::*[self::label or self::button "
            "or @role='radio' or @role='button'][1]",
        )
        choices[name] = controls[0] if controls else visible[0]

    traffic, duration = choices["领取流量"], choices["领取时长"]
    if traffic == duration or button in (traffic, duration):
        return False
    return button, traffic, duration


def selected(driver, option):
    # label 可能用 for 关联隐藏的单选框，不能仅凭颜色判断。
    return driver.execute_script("""
        const el = arguments[0];
        const radio = el.control || el.querySelector('input[type="radio"]');
        if (radio && radio.type === 'radio') return radio.checked;
        for (const key of ['aria-checked', 'aria-pressed', 'aria-selected']) {
            if (el.hasAttribute(key)) return el.getAttribute(key) === 'true';
        }
        return el.matches('.active, .selected') ? true : null;
    """, option)


def traffic_ready(driver):
    # 选择后页面可能重绘，重新获取提交按钮。任何时长信号都禁止提交。
    options = reward_options(driver)
    if not options or options == "done":
        return options
    button, traffic, duration = options
    if not button.is_enabled():
        return False
    text = button.text
    active = selected(driver, traffic)
    if "时长" in text or selected(driver, duration) or active is False:
        return False
    return button if active or "领取流量" in text else False


def reward_result(driver):
    for done in driver.find_elements(By.ID, "check-in-done"):
        if done.is_displayed():
            text = done.text
            if "时长" in text or "领取流量" in text:
                return text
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
            wait.until(checkin_state)

        # 两次刷新都完成后再选奖励，避免刷新将选择恢复为默认值。
        stage = "定位领取流量和领取时长选项（未提交）"
        options = wait.until(reward_options)
        submit = "done"
        if options != "done":
            _, traffic, _ = options
            if not selected(driver, traffic):
                traffic.click()
            stage = "确认已选领取流量（未提交）"
            submit = wait.until(traffic_ready)
        if submit == "done":
            print("页面显示已签到状态，本次无需重复签到。")
            return

        # 只提交一次，未确认奖励类型时不重试。
        stage = "提交领取流量签到"
        submit.click()
        # 等待网站自行完成安全验证；不尝试绕过或操作验证码。
        stage = "等待安全验证并启用确认签到（尚未确认提交）"
        def confirmation_or_done(d):
            result = reward_result(d)
            if result:
                return result
            buttons = d.find_elements(
                By.XPATH, "//button[normalize-space(.)='确认签到']"
            )
            for button in buttons:
                if (button.is_displayed() and button.is_enabled()
                        and button.get_attribute("aria-disabled") != "true"
                        and "disabled" not in (button.get_attribute("class") or "").split()):
                    return button
            return False

        outcome = WebDriverWait(
            driver, 90, ignored_exceptions=(StaleElementReferenceException,)
        ).until(confirmation_or_done)
        if not isinstance(outcome, str):
            stage = "确认签到（已提交，等待结果）"
            outcome.click()
            stage = "等待签到结果（已确认提交）"
            outcome = wait.until(reward_result)
        if "时长" in outcome:
            raise RuntimeError("页面返回时长奖励，与所选流量不符，请检查用户中心。")
        print("签到完成，页面已确认领取流量。")

    except TimeoutException as exc:
        # 不记录完整 URL、表单或页面文本，避免日志泄露个人信息。
        host = urlsplit(driver.current_url).hostname
        raise RuntimeError(f"{stage}超时，当前站点：{host}。") from exc
    finally:
        driver.quit()


if __name__ == "__main__":
    main()

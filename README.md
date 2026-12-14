# Neworld_SignIn

使用 GitHub Actions 和 Selenium 登录[新界用户中心](https://neworld.cloud/user)，每天检查一次签到状态。已签到时直接退出，不重复点击。

## 配置

1. 在自己的仓库中打开 **Settings → Secrets and variables → Actions**，用 **New repository secret** 添加 `USERNAME`（登录邮箱）和 `PASSWORD`（登录密码）。不要把账号密码写入代码、配置文件或日志。
2. 打开 **Actions → Neworld**。如果是新 fork 的仓库，请先启用 Actions 和该工作流。
3. 点击 **Run workflow**，选择 `main` 并运行。展开任务中的 **Neworld check-in** 查看结果。

## 时间与结果

[工作流](.github/workflows/python-publish.yml) 的 `05 20 * * *` 表示每天 UTC 20:05，即北京时间次日 **04:05**。定时任务可能排队延迟；手动运行与定时运行不会并发。修改定时配置时以 UTC 为准。

| 日志 | 含义 |
| --- | --- |
| 页面显示已签到状态 | 本次没有点击签到，不代表本次新增流量。 |
| 签到完成 | 本次已点击，页面随后显示已签到。实际到账以用户中心为准。 |
| 等待签到结果超时 | 已点击但结果未确认，先查看用户中心，避免重复操作。 |

## 维护

- [hellp.py](hellp.py) 在用户中心刷新两次，根据可见的 `check-in` 和 `check-in-done` 判断状态。登录异常时先检查 Secrets 名称和站点是否要求人工验证。
- 工作流使用 GitHub 托管的 Ubuntu 镜像和预装的 Chrome。Selenium Manager 负责驱动匹配，仓库无需保存浏览器驱动或本地凭据。

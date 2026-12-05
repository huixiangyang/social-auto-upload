# 上游修复提案（2026-12-05）

三条分支均直接基于上游 `main` 的 `ea113097bd14956975129f0008ecccd221d02218`，已推送至 `huixiangyang/social-auto-upload`。GitHub 连接器创建 PR 返回 `403 Resource not accessible by integration`，因此目前只是已推送分支，尚无 PR 编号。恢复创建权限后可使用下面的标题和正文；也可通过比较链接手动提交。

视频号定时校验已有上游 [PR #315](https://github.com/dreammis/social-auto-upload/pull/315)，本轮不重复开提案。Arc Home 的运行路径、投稿保护和配套调用方不混入这些分支。

## 验证码不进入日志

分支：`fix/douyin-verification-log`。 [打开上游比较页](https://github.com/dreammis/social-auto-upload/compare/main...huixiangyang:fix/douyin-verification-log?expand=1)

标题：`fix(douyin): keep SMS verification codes out of logs`

`_submit_sms_verify_code` 原先把完整短信验证码写入 INFO 日志，终端和持久化日志都会保存这项敏感值。此修改只记录已获取验证码，不记录具体内容；保持输入文件、终端输入、填写平台表单和文件清理行为。CLI 说明同步更新。

验证：`python -m unittest tests.test_douyin_verification_logging -v`，1 项通过；确认验证码填入、文件被消费，但日志没有验证码。差异检查通过，未登录或投稿。

## 视频号传输停滞与提交前恢复

分支：`fix/tencent-upload-stall`。 [打开上游比较页](https://github.com/dreammis/social-auto-upload/compare/main...huixiangyang:fix/tencent-upload-stall?expand=1)

标题：`fix(tencent): detect stalled transfers and bound pre-submit recovery`

上传等待改为区分媒体传输与表单等待：记录当前／最近百分比、无进展时间；百分比低于 100% 或媒体区仍可取消上传时继续等待，不因发表按钮提前可点就进入封面处理。百分比消失后仍可取消上传的状态也继续计时。100% 且不可取消后按表单等待处理。

媒体传输连续 300 秒无进展时，仅在提交前重建一次浏览器会话；第二次停滞退出。封面、定时、提交阶段的异常不进入这条恢复路径。诊断保存到系统临时目录，截图遮挡输入框、富文本和 iframe，网络诊断不保存 URL、请求正文或 Cookie。上下文关闭失败时仍回收浏览器。

验证：`python -m pytest -q tests/test_tencent_upload_progress.py`，2 项及 3 个子场景通过，使用隔离 Chrome HTML 页面与替身。覆盖按钮提前可点、百分比消失、100% 后表单等待、一次恢复、再次停滞退出和提交异常不重传。差异检查通过，未登录或投稿。

此提案只处理传输观察与提交前恢复，不包含账号政策、原创声明、持久浏览器配置或下游工作台；与 [PR #306](https://github.com/dreammis/social-auto-upload/pull/306) 涉及的表单、封面和审批逻辑分开。

## 同步文章渲染依赖锁文件

分支：`fix/article-dependency-lock`。 [打开上游比较页](https://github.com/dreammis/social-auto-upload/compare/main...huixiangyang:fix/article-dependency-lock?expand=1)

标题：`fix(deps): synchronize the lockfile with the article-rendering dependency`

`pyproject.toml` 已声明 `tinycss2>=1.4.0,<2`，但 `uv.lock` 尚未包含该依赖，当前上游执行锁文件检查会失败。此提交只补齐 `tinycss2` 和其传递依赖 `webencodings`，并记录到 CHANGELOG；没有升级其他已锁定依赖，也不改变 Python 版本范围。

验证：原上游 `uv lock --check --offline` 复现锁文件过期，应用提交后相同命令通过。按修正后的锁文件安装依赖、editable 包构建及 CLI `--help` 通过。差异检查通过。

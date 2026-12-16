# WaterApp · 健康提醒 / Health Reminders

轻量级 Windows / macOS 桌面健康提醒工具：护眼、喝水、久坐三件事，常驻系统托盘或菜单栏，支持开机自启。
A lightweight Windows / macOS desktop health reminder app for eye rest, hydration and stretching, living in the system tray or menu bar with optional auto-start.

**语言 / Language:** [中文](#中文) · [English](#english)

[![Build](https://github.com/qinjiujiu-pc/WaterApp/actions/workflows/build.yml/badge.svg)](https://github.com/qinjiujiu-pc/WaterApp/actions/workflows/build.yml)

| 主界面 Main window | 设置 Settings |
| --- | --- |
| ![主界面](screenshots/main.png) | ![设置](screenshots/settings.png) |

| 护眼 Eye rest | 喝水 Hydration | 久坐 Stretch |
| --- | --- | --- |
| ![护眼提醒](screenshots/popup_eye.png) | ![喝水提醒](screenshots/popup_water.png) | ![久坐提醒](screenshots/popup_stand.png) |

> 界面截图来自 Windows 版；macOS 版布局、文字和功能一致，仅字体与菜单位置随系统变化。
> Screenshots are from the Windows build; the macOS build has the same layout, text and features, with system fonts and a menu bar icon instead of a tray.

---

## 中文

### 功能

- **护眼提醒**：默认每 20 分钟弹一次，提示看向 6 米（20 英尺）外远眺 20 秒；弹窗带进度条和倒计时，倒计时结束自动关闭，也可点「已远眺」「关闭」或右上角 ×。
- **喝水提醒**：默认每 30 分钟弹一次，可点「喝过了」「稍后 10 分钟」「关闭」或右上角 ×；60 秒后自动关闭。
- **久坐提醒**：默认每 60 分钟弹一次，提示起身活动 2 分钟，可点「知道了」「关闭」或右上角 ×；60 秒后自动关闭。
- **全局暂停**：在主界面或托盘 / 菜单栏菜单暂停 15 / 30 / 60 分钟。暂停期间不弹提醒，倒计时保留剩余时间，恢复后继续；可点「恢复」提前结束。
- **免打扰时段**：默认工作时段 09:00–18:00、午休 12:00–13:30 静默，可在设置中单独开关或修改（时间格式 `HH:MM`，支持跨午夜时段）。静默期间不弹提醒，之后不会补发，主界面状态显示「免打扰中 / 休息中」。
- **托盘 / 菜单栏**：Windows 在屏幕右下角托盘（可能在「^」里），左键单击打开主界面，右键弹出菜单；macOS 在屏幕右上角菜单栏，点击水滴图标弹出菜单。菜单可打开主界面、切换三项提醒、暂停、恢复、退出。关闭主窗口只是隐藏，程序继续计时。
- **开机自启**：默认开启，无需管理员权限；开机启动时带 `--minimized` 只驻留托盘 / 菜单栏。
  - Windows：写入当前用户注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`（值名 `WaterApp`），关闭时删除该项。
  - macOS：写入 `~/Library/LaunchAgents/com.waterapp.reminder.plist`，关闭时删除该文件。
- **其他**：单实例（重复启动会提示程序已在运行）；提示音开关（Windows 系统提示音 / macOS 系统 Glass 提示音）；设置自动保存到 `%APPDATA%\WaterApp\config.json`（Windows）或 `~/Library/Application Support/WaterApp/config.json`（macOS）。
- **窗口置顶**：设置中开启「窗口置顶」后，主窗口始终显示在其他窗口上方（默认关闭，重启后保持）。

### 获取方式

系统要求：
- Windows 10 / 11（64 位）
- macOS 12 及以上（Apple Silicon M 系列或 Intel 均可）

**方式一：直接下载已打包版本（推荐）**

打开 [Releases](https://github.com/qinjiujiu-pc/WaterApp/releases/latest) 页面下载：

| 系统 | 下载文件 | 直接链接 |
| --- | --- | --- |
| Windows 64 位 | `WaterApp.exe` | [下载 WaterApp.exe](https://github.com/qinjiujiu-pc/WaterApp/releases/latest/download/WaterApp.exe) |
| macOS Apple Silicon（M1/M2/M3…） | `WaterApp-macOS-arm64.zip` | [下载 arm64 版](https://github.com/qinjiujiu-pc/WaterApp/releases/latest/download/WaterApp-macOS-arm64.zip) |
| macOS Intel | `WaterApp-macOS-x64.zip` | [下载 x64 版](https://github.com/qinjiujiu-pc/WaterApp/releases/latest/download/WaterApp-macOS-x64.zip) |

- **Windows**：下载 `WaterApp.exe` 后双击即可运行。
- **macOS**：下载对应架构的 zip，解压得到 `WaterApp.app`，拖入「应用程序」（Applications）文件夹。首次打开时，因应用未经过 Apple 公证，系统可能提示「无法验证开发者」：在 Finder 中右键点击 `WaterApp.app` →「打开」→ 再点「打开」；或在「系统设置 → 隐私与安全性」底部点「仍要打开」。如果提示「已损坏，无法打开」，在终端执行 `xattr -dr com.apple.quarantine /Applications/WaterApp.app` 后再打开。终端可用 `uname -m` 查看架构（`arm64` 对应 M 系列，`x86_64` 对应 Intel）。

**方式二：直接运行源码**（需要 Python 3.10 及以上，且带 tkinter）

Windows（PowerShell）：

```powershell
git clone https://github.com/qinjiujiu-pc/WaterApp.git
cd WaterApp
pip install -r requirements.txt
python main.py
```

macOS（终端）：

```bash
git clone https://github.com/qinjiujiu-pc/WaterApp.git
cd WaterApp
# 如果系统自带的 python3 没有 tkinter，用 Homebrew 安装带 Tk 的 Python
brew install python@3.12 python-tk@3.12
/opt/homebrew/bin/python3.12 -m venv .venv      # Intel 机器改为 /usr/local/bin/python3.12
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

需要静默启动到托盘 / 菜单栏时在命令后加 `--minimized`。

**方式三：自行打包**

Windows：

```powershell
pip install -r requirements.txt pyinstaller
powershell -ExecutionPolicy Bypass -File build.ps1
```

产物为 `dist\WaterApp.exe`，双击即可运行。

macOS：

```bash
pip install -r requirements.txt pyinstaller
bash build_mac.sh
```

产物为 `dist/WaterApp.app`，同时生成当前架构的压缩包 `dist/WaterApp-macOS-arm64.zip` 或 `dist/WaterApp-macOS-x64.zip`；需要 Xcode Command Line Tools（`codesign`、`ditto`）。本机打包只能产出本机架构，两种架构由 GitHub Actions 的 macOS runner 分别构建。

**自动构建与发布**：仓库中的 [`.github/workflows/build.yml`](.github/workflows/build.yml) 会在手动触发（Actions → Build → Run workflow）时分别构建 Windows 和 macOS（arm64 / x64）产物并上传为 Artifacts；推送 `v*` 标签（例如 `git tag v1.1.0 && git push origin v1.1.0`）时还会自动创建 / 更新 GitHub Release，把 `WaterApp.exe`、`WaterApp-macOS-arm64.zip`、`WaterApp-macOS-x64.zip` 附到 Release 上。源码仓库不提交 `dist/` 下的构建产物（已在 `.gitignore` 中忽略）。

> 首次运行时程序会按默认设置开启开机自启，并把自启项指向当前程序：Windows 上 exe 指向 exe 本身，从源码运行指向 `pythonw.exe main.py --minimized`；macOS 上指向 `.app` 内的可执行文件或当前 Python 解释器，之后运行打包版会自动改指向 `.app`。
> 打包版本未做代码签名 / 公证，Windows SmartScreen 和 macOS Gatekeeper 都可能给出警告，按上面说明放行即可。

### 使用说明

1. **首次启动**：Windows 双击 `WaterApp.exe`，macOS 打开 `WaterApp.app`（或源码运行 `python main.py`），会显示主界面。默认护眼、喝水、久坐三项提醒全部开启，开机自启开启。
2. **主界面**：
   - 顶部状态标签显示「工作中 / 已暂停 / 休息中」。
   - 三张卡片对应护眼、喝水、久坐，右侧开关单独开启或关闭该项；卡片下方显示「下次提醒 MM:SS」，关闭时显示「已关闭」，免打扰时段显示「免打扰中」。
   - 「全局暂停」卡片可点 15 / 30 / 60 分钟；暂停后显示「剩余 MM:SS」和「恢复」按钮。
   - 底部「设置」打开设置窗口，「退出」完全退出程序。点窗口右上角关闭按钮只会隐藏到托盘 / 菜单栏，不会退出。
3. **托盘 / 菜单栏**：
   - Windows：在屏幕右下角通知区域找到水滴图标（可能收在「^」里）。左键打开主界面；右键菜单依次为：打开主界面、三项提醒开关（带勾选状态）、暂停 15 / 30 / 60 分钟、恢复提醒、退出。
   - macOS：在屏幕右上角菜单栏找到水滴图标（图标可能被隐藏或菜单栏空间不足时收进刘海/更多区域）；点击图标弹出同样的菜单。暂停时悬停提示显示「健康提醒 · 已暂停」。
4. **提醒弹窗**：出现在主屏左下角，置顶显示，带进度条和秒数倒计时；同时只显示一个弹窗，倒计时结束自动关闭。各提醒的按钮和自动关闭时间见上方「功能」。
5. **设置**：修改后点「保存」立即生效，点「取消」或关闭窗口不保存。修改某项间隔或开关后，该项倒计时会按新间隔重新开始。

| 设置项 | 默认值 | 可调范围 / 说明 |
| --- | --- | --- |
| 护眼提醒间隔 | 20 分钟 | 1–240 分钟 |
| 远眺时长 | 20 秒 | 5–300 秒（护眼弹窗的倒计时与提示文字） |
| 喝水提醒间隔 | 30 分钟 | 1–480 分钟 |
| 久坐提醒间隔 | 60 分钟 | 1–480 分钟 |
| 活动时长 | 2 分钟 | 1–30 分钟（久坐弹窗的提示文字） |
| 工作时段 | 开，09:00 至 18:00 | 开关 + 起止时间；起止不能相同；支持跨午夜，如 22:00 至 06:00 |
| 午休静默 | 开，12:00 至 13:30 | 开关 + 起止时间；起止不能相同 |
| 开机自启 | 开 | Windows 写入 / 删除当前用户 Run 注册表项；macOS 写入 / 删除 LaunchAgent plist |
| 提示音 | 开 | 弹窗时播放系统提示音（Windows 系统声音方案；macOS Glass 提示音，受系统音量影响） |
| 窗口置顶 | 关 | 打开后主窗口始终置顶显示 |

6. **配置文件**：
   - Windows：`%APPDATA%\WaterApp\config.json`（即 `C:\Users\<用户名>\AppData\Roaming\WaterApp\config.json`）
   - macOS：`~/Library/Application Support/WaterApp/config.json`

   保存设置后生成，删除后重启恢复默认。建议先退出程序再手动修改，格式如下：

```json
{
  "eye": { "enabled": true, "interval_min": 20, "duration_sec": 20 },
  "water": { "enabled": true, "interval_min": 30 },
  "stand": { "enabled": true, "interval_min": 60, "duration_min": 2 },
  "work": {
    "enabled": true,
    "start": "09:00",
    "end": "18:00",
    "lunch_enabled": true,
    "lunch_start": "12:00",
    "lunch_end": "13:30"
  },
  "autostart": true,
  "sound": true,
  "topmost": false
}
```

超出范围或格式错误的值会被修正为默认值或限制到允许范围内。

### 常见问题

- **双击没反应 / 没窗口**：程序可能已在托盘或菜单栏中（单实例），或自启已把它静默启动；Windows 查看右下角托盘的 `^`，macOS 查看右上角菜单栏；重复启动会提示「程序已在运行」。
- **到点没有弹窗**：检查主界面对应卡片开关、是否处于全局暂停或免打扰时段；弹窗固定显示在主屏左下角。
- **开机自启动没生效**：确认设置中「开机自启」为开并保存一次。Windows 可检查 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` 是否存在 `WaterApp`；macOS 可检查 `~/Library/LaunchAgents/com.waterapp.reminder.plist` 是否存在（`plutil -lint` 可校验），系统设置里也检查是否禁止了后台项目。
- **macOS 提示无法验证开发者 / 已损坏**：见「获取方式」中的右键打开或 `xattr -dr com.apple.quarantine /Applications/WaterApp.app` 说明；程序未公证，需要手动放行一次。
- **macOS 源码运行报 `No module named '_tkinter'`**：使用 Homebrew 的 `brew install python@3.12 python-tk@3.12`，再用它创建虚拟环境运行（见方式二）。
- **exe 启动稍慢**：单文件 exe 首次启动需要解压运行时（约 1–2 秒），属正常现象。
- **卸载 / 重置**：
  - Windows：在设置中关闭「开机自启」并保存，退出程序，删除 exe；如需清除配置，删除 `%APPDATA%\WaterApp` 文件夹。
  - macOS：在菜单栏菜单中退出程序，把 `WaterApp.app` 从「应用程序」删除；删除配置 `~/Library/Application Support/WaterApp`；若不再需要自启，删除 `~/Library/LaunchAgents/com.waterapp.reminder.plist`（或在删除前先在设置里关闭开机自启）。

### 开发

```powershell
python -m unittest discover -s tests                 # 运行逻辑测试（25 项）
python assets\make_icon.py                           # 重新生成 assets\app.ico、app.icns、tray.png
powershell -ExecutionPolicy Bypass -File build.ps1   # Windows 打包 dist\WaterApp.exe
```

```bash
python -m unittest discover -s tests                 # 运行逻辑测试（25 项）
python assets/make_icon.py                           # 重新生成 assets/app.ico、app.icns、tray.png
bash build_mac.sh                                    # macOS 打包 dist/WaterApp.app 与 zip
```

| 文件 | 作用 |
| --- | --- |
| `main.py` | 入口：单实例（Windows 互斥量 / 其他平台文件锁）、托盘或菜单栏命令轮询、定时提醒主循环 |
| `reminders.py` | 纯调度逻辑（倒计时、暂停、免打扰），可独立做单元测试 |
| `config.py` | 默认配置、校验与 JSON 读写（按平台选择配置目录） |
| `autostart.py` | 开机自启：Windows 用户注册表 Run 项 / macOS LaunchAgent plist |
| `tray.py` | 托盘 / 菜单栏入口，按平台选择实现 |
| `tray_win.py` | Windows 托盘图标与右键菜单（独立线程消息循环，pywin32） |
| `tray_mac.py` | macOS 菜单栏图标与菜单（NSStatusItem，PyObjC） |
| `ui.py` | Tkinter 界面：主窗口、提醒弹窗、设置对话框 |
| `assets/` | 应用图标（ico/icns）、菜单栏模板图标及生成脚本 |
| `build.ps1` | Windows PyInstaller 打包脚本 |
| `build_mac.sh` | macOS PyInstaller 打包、临时签名与 zip 脚本 |
| `.github/workflows/build.yml` | GitHub Actions：Windows + macOS（arm64 / x64）构建与 Release 上传 |
| `tests/` | 调度、配置、自启等单元测试 |
| `screenshots/` | 界面截图 |

---

## English

### Features

- **Eye rest**: every 20 minutes by default. A popup at the bottom-left reminds you to look 6 m (20 ft) away for 20 seconds. It has a progress bar and countdown, closes automatically when the countdown ends, and can be dismissed with "Done" (已远眺), "Close" (关闭) or the × button.
- **Hydration**: every 30 minutes by default. Choose "Done" (喝过了), "Snooze 10 min" (稍后 10 分钟), "Close" (关闭) or ×; the popup closes automatically after 60 seconds.
- **Stretch / stand up**: every 60 minutes by default, reminding you to stand up and move for 2 minutes. Buttons: "Got it" (知道了), "Close" (关闭), ×; closes automatically after 60 seconds.
- **Global pause**: pause reminders for 15 / 30 / 60 minutes from the main window or the tray / menu bar menu. No reminders fire while paused; remaining time is kept and countdowns continue after resuming. Click "Resume" (恢复) to end a pause early.
- **Quiet hours**: by default reminders are silent during work hours 09:00–18:00 and lunch 12:00–13:30. Both can be toggled or edited in Settings (format `HH:MM`, midnight-crossing ranges supported). Suppressed reminders are not replayed afterwards; the status chip shows quiet/rest state.
- **System tray / menu bar**: on Windows the droplet icon sits in the notification area (possibly inside the `^` overflow), left-click opens the main window and right-click opens the menu. On macOS the icon sits in the menu bar at the top right and clicking it opens the menu. The menu has Open, the three reminder toggles, Pause 15/30/60, Resume and Quit. Closing the main window only hides it while timers keep running.
- **Auto-start**: enabled by default, no administrator rights required; starts with `--minimized` (tray / menu bar only).
  - Windows: writes `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` (value `WaterApp`); turning it off removes the value.
  - macOS: writes `~/Library/LaunchAgents/com.waterapp.reminder.plist`; turning it off removes the file.
- **Other**: single instance (a second launch shows an "already running" message), optional sound (Windows system sound / macOS Glass sound), and persistent settings in `%APPDATA%\WaterApp\config.json` (Windows) or `~/Library/Application Support/WaterApp/config.json` (macOS).
- **Always on top**: enable "窗口置顶" in Settings to keep the main window above all other windows (off by default, persisted across restarts).

### Download & Run

Requirements:
- Windows 10 / 11 (64-bit)
- macOS 12 or later (Apple Silicon or Intel)

**Option 1: download the prebuilt build (recommended)**

Go to the [Releases](https://github.com/qinjiujiu-pc/WaterApp/releases/latest) page and download:

| Platform | File | Direct link |
| --- | --- | --- |
| Windows 64-bit | `WaterApp.exe` | [Download WaterApp.exe](https://github.com/qinjiujiu-pc/WaterApp/releases/latest/download/WaterApp.exe) |
| macOS Apple Silicon (M1/M2/M3…) | `WaterApp-macOS-arm64.zip` | [Download arm64](https://github.com/qinjiujiu-pc/WaterApp/releases/latest/download/WaterApp-macOS-arm64.zip) |
| macOS Intel | `WaterApp-macOS-x64.zip` | [Download x64](https://github.com/qinjiujiu-pc/WaterApp/releases/latest/download/WaterApp-macOS-x64.zip) |

- **Windows**: download `WaterApp.exe` and double-click it to run.
- **macOS**: download the zip for your architecture, unzip it, and drag `WaterApp.app` into Applications. The app is not notarized by Apple, so on first launch macOS may say it cannot verify the developer: right-click `WaterApp.app` in Finder → "Open" → "Open" again, or use System Settings → Privacy & Security → "Open Anyway" at the bottom. If macOS says the app is damaged, run `xattr -dr com.apple.quarantine /Applications/WaterApp.app` in Terminal and open it again. Run `uname -m` in Terminal to check your architecture (`arm64` for Apple Silicon, `x86_64` for Intel).

**Option 2: run from source** (Python 3.10+ with tkinter)

Windows (PowerShell):

```powershell
git clone https://github.com/qinjiujiu-pc/WaterApp.git
cd WaterApp
pip install -r requirements.txt
python main.py
```

macOS (Terminal):

```bash
git clone https://github.com/qinjiujiu-pc/WaterApp.git
cd WaterApp
# If the system python3 has no tkinter, install a Tk-enabled Python with Homebrew
brew install python@3.12 python-tk@3.12
/opt/homebrew/bin/python3.12 -m venv .venv      # on Intel use /usr/local/bin/python3.12
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Add `--minimized` to start straight into the tray / menu bar: `python main.py --minimized`.

**Option 3: build your own**

Windows:

```powershell
pip install -r requirements.txt pyinstaller
powershell -ExecutionPolicy Bypass -File build.ps1
```

The result is `dist\WaterApp.exe`; double-click it to run.

macOS:

```bash
pip install -r requirements.txt pyinstaller
bash build_mac.sh
```

The result is `dist/WaterApp.app`, plus a zip named `dist/WaterApp-macOS-arm64.zip` or `dist/WaterApp-macOS-x64.zip` for the current architecture. Requires Xcode Command Line Tools (`codesign`, `ditto`). A local build only produces the host architecture; both architectures are built by the macOS runners in GitHub Actions.

**Automated builds and releases**: [`.github/workflows/build.yml`](.github/workflows/build.yml) builds Windows and macOS (arm64 / x64) artifacts when triggered manually (Actions → Build → Run workflow). Pushing a `v*` tag (for example `git tag v1.1.0 && git push origin v1.1.0`) also creates/updates a GitHub Release with `WaterApp.exe`, `WaterApp-macOS-arm64.zip` and `WaterApp-macOS-x64.zip` attached. Build output under `dist/` is not committed to the repository (it is ignored by `.gitignore`).

> On first launch the app enables auto-start (default) and points the startup entry at the current program: on Windows the exe points to itself, source runs point to `pythonw.exe main.py --minimized`; on macOS the LaunchAgent points to the executable inside the `.app` or to the current Python interpreter, and launching the packaged app later updates it to the `.app`.
> The builds are unsigned/unnotarized, so Windows SmartScreen and macOS Gatekeeper may warn you; allow them as described above.

### Usage

1. **First launch**: double-click `WaterApp.exe` on Windows, open `WaterApp.app` on macOS (or run `python main.py` from source). The main window appears. All three reminders and auto-start are on by default.
2. **Main window**:
   - The top status chip shows Working / Paused / Resting.
   - Each of the three cards (eye, water, stand-up) has a switch on the right to enable or disable it, and a line below showing the next reminder in `MM:SS` (or Disabled / Quiet hours).
   - The Global Pause card has 15 / 30 / 60 minute buttons; while paused it shows the remaining time and a Resume button.
   - The bottom bar has Settings and Exit. The window close button only hides the app to the tray / menu bar; use Exit to quit fully.
3. **Tray / menu bar**:
   - Windows: find the droplet icon in the notification area (it may be inside the `^` overflow). Left-click opens the window. The right-click menu contains Open, the three reminder toggles with check marks, Pause 15 / 30 / 60 min, Resume, and Exit.
   - macOS: find the droplet icon in the menu bar at the top right (it may be hidden or pushed into the overflow/notch area when the menu bar is full); clicking it opens the same menu. The tooltip reads "健康提醒 · 已暂停" while paused.
4. **Reminder popups**: they appear at the bottom-left of the primary screen, always on top, with a progress bar and a seconds countdown, and close automatically when the countdown ends. Only one popup is shown at a time. See Features above for each reminder's buttons.
5. **Settings**: click Save to apply immediately; Cancel or closing the window discards changes. Changing an interval or toggling a reminder restarts that reminder's countdown with the new interval.

| Setting | Default | Range / notes |
| --- | --- | --- |
| Eye-rest interval | 20 min | 1–240 min |
| Looking-away duration | 20 s | 5–300 s (eye popup countdown and text) |
| Hydration interval | 30 min | 1–480 min |
| Stand-up interval | 60 min | 1–480 min |
| Activity duration | 2 min | 1–30 min (text only) |
| Work hours | on, 09:00–18:00 | toggle + start/end; start must differ from end; midnight-crossing ranges supported (e.g. 22:00–06:00) |
| Lunch quiet | on, 12:00–13:30 | toggle + start/end; start must differ from end |
| Auto-start | on | Windows: adds/removes the per-user Run registry value; macOS: adds/removes the LaunchAgent plist |
| Sound | on | plays the system sound when a popup appears (Windows sound scheme; macOS Glass sound; respects system volume) |
| Always on top | off | keeps the main window above other windows |

6. **Config file**:
   - Windows: `%APPDATA%\WaterApp\config.json` (`C:\Users\<you>\AppData\Roaming\WaterApp\config.json`)
   - macOS: `~/Library/Application Support/WaterApp/config.json`

   It is created when settings are saved; delete it to restore defaults. Quit the app before editing it manually. Example:

```json
{
  "eye": { "enabled": true, "interval_min": 20, "duration_sec": 20 },
  "water": { "enabled": true, "interval_min": 30 },
  "stand": { "enabled": true, "interval_min": 60, "duration_min": 2 },
  "work": {
    "enabled": true,
    "start": "09:00",
    "end": "18:00",
    "lunch_enabled": true,
    "lunch_start": "12:00",
    "lunch_end": "13:30"
  },
  "autostart": true,
  "sound": true,
  "topmost": false
}
```

Out-of-range or malformed values fall back to defaults or are clamped to the allowed range.

### FAQ

- **Nothing seems to happen after launching**: check the notification area on Windows (inside `^`) or the menu bar on macOS — the app may already be running there (single instance), or was started minimized at logon. A second launch shows an "already running" message.
- **No popup when due**: check the reminder's switch, whether Global Pause is active, and whether the current time falls in the quiet hours. Popups always appear at the bottom-left of the primary screen.
- **Auto-start does not work**: make sure Auto-start is on in Settings and click Save once. On Windows, verify `WaterApp` exists under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`. On macOS, verify `~/Library/LaunchAgents/com.waterapp.reminder.plist` exists (`plutil -lint` validates it), and check that background items are not disabled in System Settings.
- **macOS says the developer cannot be verified / app is damaged**: see the right-click Open or `xattr -dr com.apple.quarantine /Applications/WaterApp.app` instructions under Download & Run; the app is not notarized and needs to be allowed once.
- **macOS source run fails with `No module named '_tkinter'`**: install `brew install python@3.12 python-tk@3.12` and create the virtual environment with that interpreter (see Option 2).
- **Slow exe start**: the single-file exe unpacks its runtime on first launch (roughly 1–2 s); this is expected.
- **Uninstall / reset**:
  - Windows: turn off Auto-start in Settings and save, quit the app, delete the exe, and optionally delete `%APPDATA%\WaterApp`.
  - macOS: quit the app from the menu bar, delete `WaterApp.app` from Applications, delete `~/Library/Application Support/WaterApp`, and remove `~/Library/LaunchAgents/com.waterapp.reminder.plist` if you no longer want auto-start (or turn Auto-start off in Settings before deleting the app).

### Development

```powershell
python -m unittest discover -s tests                 # logic tests (25 tests)
python assets\make_icon.py                           # regenerate assets\app.ico, app.icns, tray.png
powershell -ExecutionPolicy Bypass -File build.ps1   # build dist\WaterApp.exe
```

```bash
python -m unittest discover -s tests                 # logic tests (25 tests)
python assets/make_icon.py                           # regenerate assets/app.ico, app.icns, tray.png
bash build_mac.sh                                    # build dist/WaterApp.app and zip
```

| File | Purpose |
| --- | --- |
| `main.py` | Entry point: single instance (Windows mutex / file lock elsewhere), tray or menu-bar command polling, reminder timer loop |
| `reminders.py` | Pure scheduling logic (countdowns, pause, quiet hours), unit-testable |
| `config.py` | Defaults, validation and JSON persistence (platform-specific config directory) |
| `autostart.py` | Auto-start: Windows per-user Run registry value / macOS LaunchAgent plist |
| `tray.py` | Tray / menu-bar entry that selects the platform implementation |
| `tray_win.py` | Windows tray icon and context menu (dedicated message-pump thread, pywin32) |
| `tray_mac.py` | macOS menu-bar icon and menu (NSStatusItem, PyObjC) |
| `ui.py` | Tkinter UI: main window, reminder popups, settings dialog |
| `assets/` | App icons (ico/icns), menu-bar template icon and their generator |
| `build.ps1` | Windows PyInstaller build script |
| `build_mac.sh` | macOS PyInstaller build, ad-hoc signing and zip script |
| `.github/workflows/build.yml` | GitHub Actions: Windows + macOS (arm64 / x64) builds and release upload |
| `tests/` | Unit tests for scheduling, config and auto-start |
| `screenshots/` | UI screenshots |

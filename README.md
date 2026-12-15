# WaterApp · 健康提醒 / Health Reminders

轻量级 Windows 桌面健康提醒工具：护眼、喝水、久坐三件事，常驻系统托盘，支持开机自启。
A lightweight Windows desktop health reminder app for eye rest, hydration and stretching, living in the system tray with optional auto-start.

**语言 / Language:** [中文](#中文) · [English](#english)

| 主界面 Main window | 设置 Settings |
| --- | --- |
| ![主界面](screenshots/main.png) | ![设置](screenshots/settings.png) |

| 护眼 Eye rest | 喝水 Hydration | 久坐 Stretch |
| --- | --- | --- |
| ![护眼提醒](screenshots/popup_eye.png) | ![喝水提醒](screenshots/popup_water.png) | ![久坐提醒](screenshots/popup_stand.png) |

---

## 中文

### 功能

- **护眼提醒**：默认每 20 分钟弹一次，提示看向 6 米（20 英尺）外远眺 20 秒；弹窗带进度条和倒计时，倒计时结束自动关闭，也可点「已远眺」「关闭」或右上角 ×。
- **喝水提醒**：默认每 30 分钟弹一次，可点「喝过了」「稍后 10 分钟」「关闭」或右上角 ×；60 秒后自动关闭。
- **久坐提醒**：默认每 60 分钟弹一次，提示起身活动 2 分钟，可点「知道了」「关闭」或右上角 ×；60 秒后自动关闭。
- **全局暂停**：在主界面或托盘菜单暂停 15 / 30 / 60 分钟。暂停期间不弹提醒，倒计时保留剩余时间，恢复后继续；可点「恢复」提前结束。
- **免打扰时段**：默认工作时段 09:00–18:00、午休 12:00–13:30 静默，可在设置中单独开关或修改（时间格式 `HH:MM`，支持跨午夜时段）。静默期间不弹提醒，之后不会补发，主界面状态显示「免打扰中 / 休息中」。
- **系统托盘**：左键单击打开主界面；右键菜单可打开主界面、切换三项提醒、暂停、恢复、退出。关闭主窗口只是隐藏到托盘，程序继续计时。
- **开机自启**：默认开启，写入当前用户注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`（值名 `WaterApp`），无需管理员权限；开机启动时带 `--minimized` 只显示托盘。在设置中关闭会删除该注册表项。
- **其他**：单实例（重复启动会提示程序已在运行）；提示音开关（Windows 系统提示音）；设置自动保存到 `%APPDATA%\WaterApp\config.json`。

### 获取方式

系统要求：Windows 10 / 11（64 位）。

**方式一：直接下载已打包的 exe（推荐）**

打开 [Releases](https://github.com/qinjiujiu-pc/WaterApp/releases/latest) 页面下载 `WaterApp.exe`（即本地打包产物 `dist\WaterApp.exe`），双击即可运行；也可以直接点击[下载 WaterApp.exe](https://github.com/qinjiujiu-pc/WaterApp/releases/latest/download/WaterApp.exe)。

**方式二：直接运行源码**（需要 Python 3.10 及以上）

```powershell
git clone https://github.com/qinjiujiu-pc/WaterApp.git
cd WaterApp
pip install -r requirements.txt
python main.py
```

需要静默启动到托盘时使用 `python main.py --minimized`。

**方式三：自行打包成 exe**

```powershell
pip install -r requirements.txt pyinstaller
powershell -ExecutionPolicy Bypass -File build.ps1
```

打包产物为 `dist\WaterApp.exe`，双击即可运行。已打包版本见方式一；源码仓库不提交 `dist\` 下的可执行文件（已在 `.gitignore` 中忽略）。

> 首次运行 exe 时，程序会按默认设置开启开机自启，并把自启命令指向当前 exe；从源码运行且开启自启时，注册表项指向 `pythonw.exe main.py --minimized`，之后运行 exe 会自动改指向 exe。
> exe 未签名，Windows SmartScreen 可能提示"Windows 已保护你的电脑"，点「更多信息 → 仍要运行」即可。

### 使用说明

1. **首次启动**：直接双击 `WaterApp.exe`（或源码运行 `python main.py`）会显示主界面。默认护眼、喝水、久坐三项提醒全部开启，开机自启开启。
2. **主界面**：
   - 顶部状态标签显示「工作中 / 已暂停 / 休息中」。
   - 三张卡片对应护眼、喝水、久坐，右侧开关单独开启或关闭该项；卡片下方显示「下次提醒 MM:SS」，关闭时显示「已关闭」，免打扰时段显示「免打扰中」。
   - 「全局暂停」卡片可点 15 / 30 / 60 分钟；暂停后显示「剩余 MM:SS」和「恢复」按钮。
   - 底部「设置」打开设置窗口，「退出」完全退出程序。点窗口右上角 × 只会隐藏到托盘，不会退出。
3. **托盘**：在屏幕右下角通知区域（可能收在「^」里）找到水滴图标。左键打开主界面；右键菜单依次为：打开主界面、三项提醒开关（带勾选状态）、暂停 15 / 30 / 60 分钟、恢复提醒、退出。暂停时托盘悬停提示显示「健康提醒 · 已暂停」。
4. **提醒弹窗**：出现在主屏右上角，置顶显示，带进度条和秒数倒计时；同时只显示一个弹窗，倒计时结束自动关闭。各提醒的按钮和自动关闭时间见上方「功能」。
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
| 开机自启 | 开 | 写入 / 删除当前用户 Run 注册表项 |
| 提示音 | 开 | 弹窗时播放 Windows 系统提示音（受系统音量与声音方案影响） |

6. **配置文件**：`%APPDATA%\WaterApp\config.json`（即 `C:\Users\<用户名>\AppData\Roaming\WaterApp\config.json`）。保存设置后生成，删除后重启恢复默认。建议先退出程序再手动修改，格式如下：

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
  "sound": true
}
```

超出范围或格式错误的值会被修正为默认值或限制到允许范围内。

### 常见问题

- **双击没反应/没窗口**：程序可能已在托盘中（单实例），或自启已把它静默启动；查看屏幕右下角托盘图标，重复启动会提示"程序已在运行"。
- **到点没有弹窗**：检查主界面对应卡片开关、是否处于全局暂停或免打扰时段；弹窗固定显示在主屏右上角。
- **开机没有启动**：确认设置中「开机自启」为开并保存一次；安全软件可能拦截注册表 Run 项，可检查 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` 是否存在 `WaterApp`。
- **exe 启动稍慢**：单文件 exe 首次启动需要解压运行时（约 1–2 秒），属正常现象。
- **卸载/重置**：在设置中关闭「开机自启」并保存，退出程序，删除 exe；如需清除配置，删除 `%APPDATA%\WaterApp` 文件夹即可。

### 开发

```powershell
python -m unittest discover -s tests          # 运行逻辑测试
python assets\make_icon.py                    # 重新生成 assets\app.ico
powershell -ExecutionPolicy Bypass -File build.ps1   # 打包 dist\WaterApp.exe
```

| 文件 | 作用 |
| --- | --- |
| `main.py` | 入口：单实例、托盘命令轮询、定时提醒主循环 |
| `reminders.py` | 纯调度逻辑（倒计时、暂停、免打扰），可独立做单元测试 |
| `config.py` | 默认配置、校验与 JSON 读写 |
| `autostart.py` | 当前用户注册表开机自启 |
| `tray.py` | 托盘图标与右键菜单（独立线程消息循环） |
| `ui.py` | Tkinter 界面：主窗口、提醒弹窗、设置对话框 |
| `assets/` | 应用图标及生成脚本 |
| `tests/` | 调度与配置单元测试 |
| `screenshots/` | 界面截图 |

---

## English

### Features

- **Eye rest**: every 20 minutes by default. A popup at the top-right reminds you to look 6 m (20 ft) away for 20 seconds. It has a progress bar and countdown, closes automatically when the countdown ends, and can be dismissed with "Done" (已远眺), "Close" (关闭) or the × button.
- **Hydration**: every 30 minutes by default. Choose "Done" (喝过了), "Snooze 10 min" (稍后 10 分钟), "Close" (关闭) or ×; the popup closes automatically after 60 seconds.
- **Stretch / stand up**: every 60 minutes by default, reminding you to stand up and move for 2 minutes. Buttons: "Got it" (知道了), "Close" (关闭), ×; closes automatically after 60 seconds.
- **Global pause**: pause reminders for 15 / 30 / 60 minutes from the main window or the tray menu. No reminders fire while paused; remaining time is kept and countdowns continue after resuming. Click "Resume" (恢复) to end a pause early.
- **Quiet hours**: by default reminders are silent during work hours 09:00–18:00 and lunch 12:00–13:30. Both can be toggled or edited in Settings (format `HH:MM`, midnight-crossing ranges supported). Suppressed reminders are not replayed afterwards; the status chip shows quiet/rest state.
- **System tray**: left-click the tray icon to open the main window; right-click for Open, the three reminder toggles, Pause 15/30/60, Resume and Quit. Closing the main window only hides it to the tray while timers keep running.
- **Auto-start**: enabled by default. It writes `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` (value `WaterApp`), so no administrator rights are required. At logon it starts with `--minimized` (tray only). Turning it off in Settings removes the entry.
- **Other**: single instance (a second launch shows an "already running" message), optional sound (Windows system sound), and persistent settings in `%APPDATA%\WaterApp\config.json`.

### Download & Run

Requirements: Windows 10 / 11 (64-bit).

**Option 1: download the prebuilt exe (recommended)**

Go to the [Releases](https://github.com/qinjiujiu-pc/WaterApp/releases/latest) page and download `WaterApp.exe` (the same file as the `dist\WaterApp.exe` build output), then double-click it to run. Direct link: [download WaterApp.exe](https://github.com/qinjiujiu-pc/WaterApp/releases/latest/download/WaterApp.exe).

**Option 2: run from source** (Python 3.10+)

```powershell
git clone https://github.com/qinjiujiu-pc/WaterApp.git
cd WaterApp
pip install -r requirements.txt
python main.py
```

Add `--minimized` to start straight into the tray: `python main.py --minimized`.

**Option 3: build your own exe**

```powershell
pip install -r requirements.txt pyinstaller
powershell -ExecutionPolicy Bypass -File build.ps1
```

The result is `dist\WaterApp.exe`; double-click it to run. A prebuilt copy is available via Option 1. Build output under `dist\` is not committed to the repository (it is ignored by `.gitignore`).

> On first launch the exe enables auto-start (default) and points the Run entry at the current exe. When running from source with auto-start enabled, the entry points to `pythonw.exe main.py --minimized`; launching the exe later updates it to the exe.
> The exe is unsigned, so Windows SmartScreen may warn you. Choose "More info" → "Run anyway".

### Usage

1. **First launch**: double-click `WaterApp.exe` (or run `python main.py`). The main window appears. All three reminders and auto-start are on by default.
2. **Main window**:
   - The top status chip shows Working / Paused / Resting.
   - Each of the three cards (eye, water, stand-up) has a switch on the right to enable or disable it, and a line below showing the next reminder in `MM:SS` (or Disabled / Quiet hours).
   - The Global Pause card has 15 / 30 / 60 minute buttons; while paused it shows the remaining time and a Resume button.
   - The bottom bar has Settings and Exit. The window × only hides the app to the tray; use Exit to quit fully.
3. **Tray**: find the droplet icon in the notification area (it may be inside the `^` overflow). Left-click opens the window. The right-click menu contains Open, the three reminder toggles with check marks, Pause 15 / 30 / 60 min, Resume, and Exit. The tray tooltip reads "健康提醒 · 已暂停" while paused.
4. **Reminder popups**: they appear at the top-right of the primary screen, always on top, with a progress bar and a seconds countdown, and close automatically when the countdown ends. Only one popup is shown at a time. See Features above for each reminder's buttons.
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
| Auto-start | on | adds/removes the per-user Run registry value |
| Sound | on | plays the Windows system sound when a popup appears |

6. **Config file**: `%APPDATA%\WaterApp\config.json` (`C:\Users\<you>\AppData\Roaming\WaterApp\config.json`). It is created when settings are saved; delete it to restore defaults. Quit the app before editing it manually. Example:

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
  "sound": true
}
```

Out-of-range or malformed values fall back to defaults or are clamped to the allowed range.

### FAQ

- **Nothing seems to happen after launching**: check the notification area — the app may already be running there (single instance), or was started minimized at logon. A second launch shows an "already running" message.
- **No popup when due**: check the reminder's switch, whether Global Pause is active, and whether the current time falls in the quiet hours. Popups always appear at the top-right of the primary screen.
- **Auto-start does not work**: make sure Auto-start is on in Settings and click Save once. Security software can block Run entries; verify `WaterApp` exists under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`.
- **Slow exe start**: the single-file exe unpacks its runtime on first launch (roughly 1–2 s); this is expected.
- **Uninstall / reset**: turn off Auto-start in Settings and save, quit the app, delete the exe, and optionally delete `%APPDATA%\WaterApp`.

### Development

```powershell
python -m unittest discover -s tests                   # logic tests
python assets\make_icon.py                             # regenerate assets\app.ico
powershell -ExecutionPolicy Bypass -File build.ps1     # build dist\WaterApp.exe
```

| File | Purpose |
| --- | --- |
| `main.py` | Entry point: single instance, tray command polling, reminder timer loop |
| `reminders.py` | Pure scheduling logic (countdowns, pause, quiet hours), unit-testable |
| `config.py` | Defaults, validation and JSON persistence |
| `autostart.py` | Per-user registry auto-start |
| `tray.py` | Tray icon and context menu on a dedicated message-pump thread |
| `ui.py` | Tkinter UI: main window, reminder popups, settings dialog |
| `assets/` | App icon and its generator script |
| `tests/` | Unit tests for scheduling and config |
| `screenshots/` | UI screenshots |

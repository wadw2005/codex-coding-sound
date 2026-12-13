# Codex Coding Sound

Windows 上的 Codex 声音提示插件原型。无需盯着窗口，就能听到工作节奏、授权请求和任务结束提示。声音由 Python 在本地随机合成。

[English](README.md) · 简体中文 · [MIT 许可证](LICENSE)

任何人都可以使用、修改、合并、发布和再分发本原型，也可以用于商业项目。分发源代码或其重要部分时请保留原版权声明和许可声明。

## 安装

需要 Windows、支持插件和 Hooks 的 Codex、Git 和官方 Python 3.12 或更高版本（含 py 启动器、Tk 和 winsound）。不需要 pip 依赖。先检查源码，尤其是插件目录中的 hooks/hooks.json、sound.py 和 observe.ps1。

```powershell
git clone https://github.com/wadw2005/codex-coding-sound.git
cd codex-coding-sound
codex plugin marketplace add .
codex plugin add coding-sound@coding-sound
```

重启 Codex，在设置的 Hooks 页面或 CLI 的 `/hooks` 中审核并信任插件命令。保留克隆目录，双击 `panel.cmd` 试听并保存音量、八度、音色、停顿容限等设置。旧版本用户请先停用原有同类 Hooks，避免双响。

## 手动验收

1. 打开 `panel.cmd`，从较低音量开始，依次试听七种状态。
2. 工作音每秒 1 拍。回答音每秒 4 拍。任务结束应听到四个逐渐升高的音符。
3. 保存设置，在可见的 Codex 聊天窗口发送一条较长的问题，对比真实输出与面板试听。若只有试听可用，检查插件是否开启以及五个 Hooks 是否已信任。

## 听感与限制

- 工作音每秒 1 拍，默认降一个八度。回答音每秒 4 拍。结束时播放高音上行旋律。
- 支持任务开始、工具调用、请求授权、可识别的工具错误和结束提示。试听可独立于自动播放开关使用。
- 工作音表示任务活动。回答切换依靠 Windows UI Automation 估计可见文字增长，无法读取模型内部思考。窗口最小化、切换聊天、多窗口、客户端界面变化时可能漏响或误响。只使用 CLI 时没有桌面文字检测。
- 这是按个人使用场景发布的原型，未对不同 Windows 和 Codex 版本做全面兼容测试。

## 数据与卸载

插件在本机读取 Hook 事件，观察器通过 Windows PowerShell 访问 Codex 或 ChatGPT 桌面窗口的辅助功能文本，依据角色和长度变化切换节拍。不会主动上传或保存聊天正文。设置、短时事件队列、状态及频率日志保存在 `%LOCALAPPDATA%\CodexCodingSound`。不希望窗口被观察时请禁用插件，单独静音不会关闭观察器。

```powershell
codex plugin remove coding-sound@coding-sound
codex plugin marketplace remove coding-sound
```

重启后可自行移除克隆目录和本地设置。设计灵感来自 [dsh-coding-sound](https://github.com/mhlywxl/dsh-coding-sound)。欢迎任何人 Fork、修改、独立发布或提交 PR。分发时请保留 MIT 版权和许可声明。

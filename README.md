# Codex Coding Sound

**[简体中文 · 安装与试听](README.zh-CN.md)** · English · [MIT](LICENSE)

A Windows prototype that turns Codex activity into locally synthesized sound. The settings panel is in Simplified Chinese. Anyone may fork, modify, redistribute or sell a copy under the MIT license. Keep the copyright and license notices.

## Install

Use a version of Codex with plugin hooks, Git, Windows PowerShell and Python 3.12+ with the Windows `py` launcher, Tk and winsound. No pip packages are required. Review the code and hook commands before enabling them.

```powershell
git clone https://github.com/wadw2005/codex-coding-sound.git
cd codex-coding-sound
codex plugin marketplace add .
codex plugin add coding-sound@coding-sound
```

Restart Codex and review the five hooks in Settings → Hooks or CLI `/hooks`. Disable any older copy first. Keep the clone and open `panel.cmd` to preview each cue and save your settings.

## What to listen for

Work pulses once a second, one octave lower by default. Visible answers pulse four times a second. Four rising notes mark completion. Separate sounds signal a new turn, tool use, approval requests and detected tool errors.

## Privacy and limitations

While active, the plugin processes hook events and uses Windows UI Automation to inspect accessible text in a Codex or ChatGPT desktop window. It estimates response timing from changes in visible text length. Switching chats, minimizing the window, multiple windows or UI changes can cause false or missed cues. CLI-only sessions lack the desktop text signal.

The plugin does not save or upload chat text. Local settings, temporary event files and playback diagnostics live in `%LOCALAPPDATA%\CodexCodingSound`. Muting does not disable observation. Disable the plugin to stop monitoring.

## Remove

```powershell
codex plugin remove coding-sound@coding-sound
codex plugin marketplace remove coding-sound
```

Restart Codex. The clone and local settings can then be removed separately.

Inspired by [dsh-coding-sound](https://github.com/mhlywxl/dsh-coding-sound).

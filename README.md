# PDF文档解释器（选择区域快速解析）

一个基于 Python 与 PyQt6 的桌面应用，用于在屏幕上框选任意区域并通过本地 Ollama LLaVA 模型进行解析/翻译，结果显示在可拖动、可缩放的面板中。

当前版本已回滚为纯「图片 → LLM」流程，不使用 OCR，以避免文本乱码问题。已适配 macOS 与 Windows。

## 功能特性

- 🎯 透明选择模式：全屏叠层框选区域，释放鼠标即开始解析
- 📸 局部截图：使用 `QScreen` 直接抓取选区，避免剪贴板慢路径
- 🤖 多模态解析：将截图发送至本地 Ollama LLaVA 模型处理
- 💬 翻译面板：可拖动、缩放，解析后自动展示结果
- ⌨️ 全局快捷键：`Command+Control+w` 切换选择模式，`Command+Control+e` 退出程序
- 🛑 无 OCR：已禁用 OCR 与文本翻译路径，专注稳定输出

## 系统要求

- macOS（建议 M 系列芯片）或 Windows 10/11
- Python 3.8+
- Ollama 本地服务

## 安装步骤

1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

2. 安装并配置 Ollama：
   ```bash
   # 安装 Ollama
   curl -fsSL https://ollama.ai/install.sh | sh

   # 拉取 LLaVA 模型（示例）
   ollama pull llava

   # 启动 Ollama 服务（后台运行）
   ollama serve
   ```

3. 运行应用程序：
   - macOS：
     ```bash
     python start_app.py
     ```
   - Windows：
     ```bash
     python start_app.py
     ```

## 使用方法

1. 按 `Command+Control+w` 进入选择模式；拖动鼠标框选区域
2. 释放鼠标后自动截图并解析，结果显示在翻译面板
3. 按 `ESC` 退出选择模式（翻译面板保持显示）
4. 按 `Command+Control+e` 安全退出程序

## 权限与平台差异

- macOS：
  - 屏幕录制：系统偏好设置 → 安全性与隐私 → 隐私 → 屏幕录制（允许当前终端/IDE）
  - 辅助功能：系统偏好设置 → 安全性与隐私 → 隐私 → 辅助功能（用于全局快捷键与窗口控制）
- Windows：
  - 首次使用可能弹出防火墙提示，请允许 `11434` 端口供 Ollama 服务使用
  - 高 DPI 显示器下若截取区域偏移，建议将系统缩放调整为 100% 再试

## 项目结构

```
DocumentInterpreter/
├── start_app.py         # 启动脚本（包含全局快捷键与应用初始化）
├── main.py              # 主应用逻辑（选择流程、截图与结果更新）
├── overlay_window.py    # 透明选择叠层与翻译面板
├── screenshot_manager.py# QScreen 截图实现
├── ollama_client.py     # 与 Ollama 的 HTTP API 交互
├── hotkey_manager.py    # 全局快捷键（pynput）
├── config.py            # 基础配置
├── requirements.txt     # 依赖文件
└── README.md            # 项目说明
```

## 常见问题

- Ollama 服务连接失败：确保服务已启动 `ollama serve`
- 模型不可用/未拉取：执行 `ollama pull llava` 拉取模型
- 无法截图：
  - macOS：检查屏幕录制权限是否授予终端/IDE
  - Windows：确认未被安全软件拦截，并尝试关闭高 DPI 缩放
- 快捷键不可用：
  - macOS：使用 `Command+Control+w` / `Command+Control+e`
  - Windows：使用 `Ctrl+Shift+W` / `Ctrl+Shift+E`

## 开发说明

本项目针对 macOS 优化，采用 `QScreen` 进行高效截图，并通过 LLaVA 进行多模态解析。为确保稳定输出，当前版本已禁用 OCR 与文本翻译管道。

## 许可证

MIT License
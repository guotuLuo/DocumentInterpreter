#!/usr/bin/env python3
import os
import sys
import threading

# 按平台设置环境变量
if sys.platform == "darwin":
    # macOS: 修复输入法与窗口层
    os.environ["QT_MAC_WANTS_LAYER"] = "1"
    os.environ["QT_LOGGING_RULES"] = "qt.accessibility.atspi=false"
    os.environ["QT_QPA_PLATFORM"] = "cocoa"
    os.environ["IM_MODULE"] = "none"
elif sys.platform.startswith("win"):
    # Windows: 让Qt自动选择windows平台插件，清理无关设置
    os.environ.pop("QT_QPA_PLATFORM", None)
    os.environ.pop("QT_MAC_WANTS_LAYER", None)
    os.environ.pop("IM_MODULE", None)
    # 保留日志规则不会影响Windows
    os.environ["QT_LOGGING_RULES"] = os.environ.get("QT_LOGGING_RULES", "")

def main():
    try:
        # 检查pynput是否安装
        try:
            from pynput import keyboard
            from hotkey_manager import HotkeyManager
            use_global_hotkey = True
        except ImportError:
            use_global_hotkey = False
            print("⚠️  未安装pynput，全局快捷键不可用")
            print("📝 请运行: pip install pynput 来启用全局快捷键")
            
        from main import PDFTranslatorApp
        from PyQt6.QtWidgets import QApplication

        app = QApplication(sys.argv)
        translator = PDFTranslatorApp(app)  # 传递app实例

        # 设置全局快捷键（如果可用）
        if use_global_hotkey:
            hotkey_manager = HotkeyManager()
            translator.hotkey_manager = hotkey_manager  # 传递hotkey_manager的引用
            hotkey_manager.toggle_signal.connect(translator.toggle_selection_mode)
            hotkey_manager.exit_signal.connect(translator.exit_signal)

            # 在新线程中启动快捷键监听
            hotkey_thread = threading.Thread(target=hotkey_manager.start)
            hotkey_thread.daemon = True
            translator.hotkey_thread = hotkey_thread  # Pass thread reference
            hotkey_thread.start()
            
            print("✅ 全局快捷键已启用")
        else:
            print("📝 使用内置快捷键支持")
            
        print("=" * 50)
        print("🚀 PDF翻译工具已启动!")
        print("=" * 50)
        if sys.platform == "darwin":
            print("🎯 Command+Control+w - 开始选择区域")
            print("⏹️  ESC - 退出选择模式（翻译框保持显示）")
            print("🔄 翻译框 - 可拖动标题栏移动，拖拽右下角缩放")
            print("🔚 Command+Control+e - 退出程序")
        else:
            print("🎯 Ctrl+Shift+W - 开始选择区域")
            print("⏹️  ESC - 退出选择模式（翻译框保持显示）")
            print("🔄 翻译框 - 可拖动标题栏移动，拖拽右下角缩放")
            print("🔚 Ctrl+Shift+E - 退出程序")
        print("=" * 50)
        
        return app.exec()
        
    except Exception as e:
        print(f"❌ 应用程序错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
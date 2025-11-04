import threading
import sys
from pynput import keyboard
from PyQt6.QtCore import QObject, pyqtSignal

class HotkeyManager(QObject):
    toggle_signal = pyqtSignal()
    exit_signal = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.listener = None
        self.is_running = False

    def start(self):
        """开始监听快捷键"""
        try:
            self.is_running = True

            # 定义快捷键组合
            if sys.platform == 'darwin':
                toggle_combo = '<cmd>+<ctrl>+w'
                exit_combo = '<cmd>+<ctrl>+e'
                print("🎯 全局快捷键已启用:")
                print("   Command+Control+w - 切换选择模式")
                print("   Command+Control+e - 安全退出程序")
            else:
                toggle_combo = '<ctrl>+<shift>+w'
                exit_combo = '<ctrl>+<shift>+e'
                print("🎯 全局快捷键已启用:")
                print("   Ctrl+Shift+W - 切换选择模式")
                print("   Ctrl+Shift+E - 安全退出程序")

            self.hotkeys = {
                'toggle': keyboard.HotKey(
                    keyboard.HotKey.parse(toggle_combo),
                    self.on_toggle_hotkey
                ),
                'exit': keyboard.HotKey(
                    keyboard.HotKey.parse(exit_combo),
                    self.on_exit_hotkey
                )
            }

            def on_press(key):
                for hotkey in self.hotkeys.values():
                    hotkey.press(self.listener.canonical(key))

            def on_release(key):
                for hotkey in self.hotkeys.values():
                    hotkey.release(self.listener.canonical(key))

            self.listener = keyboard.Listener(on_press=on_press, on_release=on_release)
            self.listener.start()
            # 提示信息已在上方按平台输出

        except ImportError:
            print("⚠️  未安装pynput，全局快捷键不可用")
            print("📝 请运行: pip install pynput")
        except Exception as e:
            print(f"❌ 快捷键监听错误: {e}")

    def on_toggle_hotkey(self):
        """切换选择模式快捷键"""
        print("🎯 切换选择模式快捷键触发")
        self.toggle_signal.emit()

    def on_exit_hotkey(self):
        """退出程序快捷键"""
        print("🔚 安全退出程序快捷键触发")
        self.exit_signal.emit()

    def stop(self):
        """停止监听"""
        self.is_running = False
        if self.listener:
            self.listener.stop()
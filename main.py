import os
import sys
import threading
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer, Qt, pyqtSignal, QObject

# 在导入PyQt模块之前按平台设置环境变量
if sys.platform == "darwin":
    os.environ["QT_MAC_WANTS_LAYER"] = "1"
    os.environ["QT_LOGGING_RULES"] = "qt.accessibility.atspi=false"
else:
    # Windows/Linux 保持默认即可
    pass

class PDFTranslatorApp(QObject):
    update_ui_signal = pyqtSignal(str, str)
    exit_signal = pyqtSignal()

    def __init__(self, app):
        super().__init__()
        # 延迟导入，确保环境变量已设置
        from overlay_window import OverlayWindow
        from screenshot_manager import ScreenshotManager
        from ollama_client import OllamaClient

        # 创建QApplication实例
        self.app = app

        # 设置应用属性
        self.overlay = OverlayWindow()
        self.screenshot_manager = ScreenshotManager()
        self.ollama_client = OllamaClient()
        self.hotkey_manager = None  # 添加hotkey_manager的引用
        self.hotkey_thread = None  # 添加hotkey线程的引用

        self.current_selection = None
        self.processing = False
        self.is_active = False
        # 回滚到无 OCR 的简单流程，不需要缓存与防抖

        self.setup_connections()
        self.update_ui_signal.connect(self._safe_update_ui)
        self.exit_signal.connect(self.exit_application)

    def setup_connections(self):
        """设置信号连接"""
        self.overlay.selection_changed.connect(self.on_selection_changed)
        self.overlay.selection_finished.connect(self.on_selection_finished)

    def on_selection_changed(self, rect):
        """选区变化回调"""
        if not self.is_active:
            return

        self.current_selection = rect
        # 直接触发处理（回滚到原始行为）
        self.process_selection_async()

    def on_selection_finished(self):
        """选区完成回调"""
        self.is_active = False
        print("⏹️  退出选择模式，翻译框保持显示")

    def toggle_selection_mode(self):
        """切换选择模式"""
        if self.is_active:
            self.overlay.hide_selection_mode()
            self.is_active = False
            print("⏹️  退出选择模式")
        else:
            self.overlay.enter_selection_mode()
            self.is_active = True
            print("🎯 进入选择模式 - 拖动鼠标选择区域")

    def exit_application(self):
        """安全退出应用程序"""
        print("🔚 正在安全退出程序...")
        if self.hotkey_manager:
            self.hotkey_manager.stop()

        # 等待快捷键监听线程结束
        if self.hotkey_thread:
            self.hotkey_thread.join()

        QApplication.instance().quit()

    def process_selection_async(self):
        """异步处理选区内容"""
        if self.processing or not self.current_selection:
            return

        self.processing = True

        # 在UI线程中更新状态
        self.overlay.update_translation("🔄 正在解析中...")

        # 在新线程中处理
        thread = threading.Thread(target=self._process_selection_thread)
        thread.daemon = True
        thread.start()

    def _process_selection_thread(self):
        """处理选区的线程函数"""
        try:
            print("Thread: 正在处理选区...")
            # 截图
            image_bytes = self.screenshot_manager.capture_area(self.current_selection)
            if image_bytes:
                print(f"📸 截图已在内存中准备就绪")
                # 直接走图片 → LLM（回滚到无 OCR 的版本）
                result = self.ollama_client.process_image(image_bytes)
                print(f"Thread: Ollama 返回结果: {result}")

                # 使用信号在主线程中安全更新UI
                # 根据结果内容判断成功/失败
                if result and result != "翻译失败" and not str(result).startswith("API请求失败") and not str(result).startswith("❌"):
                    print("Thread: 准备在主线程中更新UI...")
                    self.update_ui_signal.emit(f"✅ 解析完成:\n\n{result}", "✅ 解析完成")
                else:
                    print("Thread: 解析失败或返回错误信息")
                    self.update_ui_signal.emit(str(result) if result else "❌ 解析失败，请重试", "❌ 解析失败")

        except Exception as e:
            error_msg = f"❌ 处理错误: {str(e)}"
            print(error_msg)
            # 使用QTimer在主线程中安全执行UI更新
            self.update_ui_signal.emit(error_msg, error_msg)
        finally:
            print("Thread: 处理完成，重置 processing 标志")
            self.processing = False

    def _safe_update_ui(self, translation_text, log_message):
        """在主线程中安全更新UI"""
        try:
            print(f"UI-Update: 准备更新UI，内容: {translation_text}")
            if hasattr(self, 'overlay') and self.overlay:
                self.overlay.update_translation(translation_text)
                print("UI-Update: UI 更新成功")
            print(log_message)
        except Exception as e:
            print(f"UI更新错误: {e}")

    def run(self):
        """运行应用"""
        print("🚀 PDF翻译工具已启动")
        print("🎯 按下 Command+Control+w 开始选择区域")
        print("⏹️  按 ESC 键退出选择模式（翻译框保持显示）")
        print("🔄 翻译框可拖动、缩放和自动调整大小")
        print("🔚 按下 Command+Control+e 安全退出程序")
        return self.app.exec()
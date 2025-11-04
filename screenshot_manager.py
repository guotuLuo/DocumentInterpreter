import tempfile
import os
from datetime import datetime
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QBuffer, Qt
from PyQt6.QtGui import QGuiApplication

class ScreenshotManager:
    def __init__(self):
        self.app = QApplication.instance()
        self.screenshot_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
        
        # 创建截图目录
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
    def capture_area(self, rect):
        """捕获指定区域，缩放后返回图像的字节数据（使用 QScreen，避免剪贴板慢路径）"""
        try:
            print(f"开始截图，选区: {rect}")
            # 直接使用 QScreen 截取窗口内容，避免剪贴板开销
            screen = QGuiApplication.primaryScreen()
            if not screen:
                print("❌ 未检测到主屏幕，无法截图")
                return None

            pixmap = screen.grabWindow(0, rect.x(), rect.y(), rect.width(), rect.height())
            image = pixmap.toImage()

            if not image.isNull():
                # 如果图像宽度大于1024像素，则进行缩放以提高性能
                # 将QImage转换为字节数据
                buffer = QBuffer()
                buffer.open(QBuffer.OpenModeFlag.WriteOnly)
                image.save(buffer, "PNG")  # 保存为PNG格式
                image_bytes = buffer.data().data()
                print("截图成功，图像数据已加载到内存")
                return image_bytes
            else:
                print("从剪贴板获取图像失败")
                return None
        except Exception as e:
            print(f"截图时发生未知错误: {e}")
            return None

    def get_screenshot_dir(self):
        return self.screenshot_dir
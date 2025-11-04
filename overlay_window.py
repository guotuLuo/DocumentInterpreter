from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout, QApplication, QSizePolicy, QTextEdit
from PyQt6.QtCore import Qt, QRect, pyqtSignal, QPoint, QTimer
from PyQt6.QtGui import QPainter, QColor, QMouseEvent, QKeyEvent, QGuiApplication, QCursor

class ResizableTranslationPanel(QWidget):
    """可拖动、缩放和自动调整大小的翻译面板"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True)

        self.dragging = False
        self.resizing = False
        self.drag_position = QPoint()
        self.resize_start_pos = QPoint()
        self.resize_start_geometry = QRect()

        self.min_width = 300
        self.min_height = 150
        self.max_width = 800
        self.max_height = 600

        self.original_size = QPoint(350, 220)

        self.edge_margin = 8
        self._edge_flags = {
            "top": False, "bottom": False, "left": False, "right": False,
        }

        self.setup_ui()

    def setup_ui(self):
        """初始化UI"""
        self.setStyleSheet("""
            ResizableTranslationPanel {
                background-color: white; /* Changed from transparent */
                border: 2px solid #007AFF;
                border-radius: 12px;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            }
            QScrollBar:vertical {
                border: none;
                background: transparent;
                width: 8px;
                margin: 0;
            }
            QScrollBar::handle:vertical {
                background: #CCCCCC;
                min-height: 20px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #AAAAAA;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }
        """)
        self.resize(self.original_size.x(), self.original_size.y())

        # 内容布局
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)

        # 标题栏（可拖动区域）
        self.title_bar = QLabel("📖 翻译结果")
        self.title_bar.setStyleSheet("""
            QLabel {
                color: #333333;
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
                background: transparent;
                border-bottom: 1px solid #E0E0E0;
                margin-bottom: 10px;
            }
        """)
        self.title_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_bar.mousePressEvent = self.title_bar_mouse_press
        self.title_bar.mouseMoveEvent = self.title_bar_mouse_move
        self.title_bar.mouseReleaseEvent = self.title_bar_mouse_release

        # 翻译内容
        self.translation_content = QTextEdit()
        self.translation_content.setReadOnly(True)
        self.translation_content.setText(
            "🎯 按下 Command+Control+w 开始选择区域\n\n"
            "选择后系统会自动解析内容并显示在这里"
        )
        self.translation_content.setStyleSheet("""
            QTextEdit {
                color: #333333;
                font-size: 14px;
                background: transparent;
                border: none;
            }
        """)

        layout.addWidget(self.title_bar)
        layout.addWidget(self.translation_content)
        self.setLayout(layout)

    def title_bar_mouse_press(self, event):
        """标题栏鼠标按下事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def title_bar_mouse_move(self, event):
        """标题栏鼠标移动事件"""
        if self.dragging:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def title_bar_mouse_release(self, event):
        """标题栏鼠标释放事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            event.accept()

    def _update_edge_flags(self, pos):
        """Update flags based on mouse position over edges."""
        rect = self.rect()
        self._edge_flags["top"] = pos.y() < self.edge_margin
        self._edge_flags["bottom"] = pos.y() > rect.height() - self.edge_margin
        self._edge_flags["left"] = pos.x() < self.edge_margin
        self._edge_flags["right"] = pos.x() > rect.width() - self.edge_margin

    def mousePressEvent(self, event):
        """Handle mouse press for resizing."""
        if event.button() == Qt.MouseButton.LeftButton and any(self._edge_flags.values()):
            self.resizing = True
            self.resize_start_pos = event.globalPosition().toPoint()
            self.resize_start_geometry = self.geometry()
            event.accept()
        else:
            event.ignore()

    def mouseMoveEvent(self, event):
        """Handle mouse move for resizing and cursor changes."""
        if self.resizing:
            delta = event.globalPosition().toPoint() - self.resize_start_pos
            new_geom = QRect(self.resize_start_geometry)

            if self._edge_flags["top"]:
                new_geom.setTop(new_geom.top() + delta.y())
            if self._edge_flags["bottom"]:
                new_geom.setBottom(new_geom.bottom() + delta.y())
            if self._edge_flags["left"]:
                new_geom.setLeft(new_geom.left() + delta.x())
            if self._edge_flags["right"]:
                new_geom.setRight(new_geom.right() + delta.x())

            # Enforce minimum size
            if new_geom.width() < self.min_width:
                if self._edge_flags["left"]:
                    new_geom.setLeft(new_geom.right() - self.min_width)
                else:
                    new_geom.setWidth(self.min_width)
            
            if new_geom.height() < self.min_height:
                if self._edge_flags["top"]:
                    new_geom.setTop(new_geom.bottom() - self.min_height)
                else:
                    new_geom.setHeight(self.min_height)

            self.setGeometry(new_geom)
            event.accept()
        else:
            self._update_edge_flags(event.position().toPoint())
            
            top_left = self._edge_flags["top"] and self._edge_flags["left"]
            top_right = self._edge_flags["top"] and self._edge_flags["right"]
            bottom_left = self._edge_flags["bottom"] and self._edge_flags["left"]
            bottom_right = self._edge_flags["bottom"] and self._edge_flags["right"]

            if top_left or bottom_right:
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif top_right or bottom_left:
                self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            elif self._edge_flags["top"] or self._edge_flags["bottom"]:
                self.setCursor(Qt.CursorShape.SizeVerCursor)
            elif self._edge_flags["left"] or self._edge_flags["right"]:
                self.setCursor(Qt.CursorShape.SizeHorCursor)
            else:
                self.setCursor(Qt.CursorShape.ArrowCursor)
            event.ignore()

    def mouseReleaseEvent(self, event):
        """Handle mouse release to stop resizing."""
        if event.button() == Qt.MouseButton.LeftButton and self.resizing:
            self.resizing = False
            event.accept()
        else:
            event.ignore()

            
    def update_translation(self, text):
        """更新翻译内容"""
        self.translation_content.setText(text)

class OverlayWindow(QWidget):
    selection_changed = pyqtSignal(QRect)
    selection_finished = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.selection_start = None
        self.selection_end = None
        self.current_selection = None
        self.is_selecting = False
        self.is_in_selection_mode = False
        
        self.setup_window_properties()
        self.setup_ui()
        
    def setup_window_properties(self):
        """设置窗口属性为悬浮、透明、无边框"""
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # 设置窗口为全屏
        screen = QGuiApplication.primaryScreen()
        if screen:
            self.setGeometry(screen.geometry())
        
    def setup_ui(self):
        """初始化UI"""
        self.setStyleSheet("background: transparent;")
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        
        # 可拖动缩放的翻译面板
        self.translation_panel = ResizableTranslationPanel()
        self.translation_panel.hide()
        
        # 提示标签（只在选择模式显示）
        self.tip_label = QLabel("拖动鼠标选择区域 • 按 ESC 退出选择模式", self)
        self.tip_label.setStyleSheet("""
            QLabel {
                background-color: rgba(0, 0, 0, 0.7);
                color: white;
                padding: 8px 16px;
                border-radius: 16px;
                font-size: 13px;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            }
        """)
        self.tip_label.setFixedSize(280, 35)
        self.tip_label.move(20, 20)
        self.tip_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tip_label.hide()
        
    def enter_selection_mode(self):
        """进入选择模式"""
        self.is_in_selection_mode = True
        self.tip_label.show()
        self.current_selection = None
        self.is_selecting = False
        self.show()
        self.raise_()
        self.activateWindow()
        
    def hide_selection_mode(self):
        """隐藏选择模式（但保留翻译框）"""
        self.is_in_selection_mode = False
        self.tip_label.hide()
        self.current_selection = None
        self.is_selecting = False
        self.hide()
        self.selection_finished.emit()
        
    def keyPressEvent(self, event: QKeyEvent):
        """键盘事件处理"""
        if event.key() == Qt.Key.Key_Escape and self.is_in_selection_mode:
            # ESC 只退出选择模式，保留翻译框
            self.hide_selection_mode()
        elif (event.key() == Qt.Key.Key_E and 
              event.modifiers() == (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.MetaModifier)):
            # Command+Control+E 退出程序 - 安全退出
            self.safe_exit()
        elif (event.key() == Qt.Key.Key_Q and 
              event.modifiers() == (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.MetaModifier)):
            # Command+Control+Q 切换选择模式
            pass  # 由主程序处理
            
    def safe_exit(self):
        """安全退出程序"""
        print("🔚 安全退出程序...")
        # 先隐藏所有窗口
        if hasattr(self, 'translation_panel'):
            self.translation_panel.close()
        self.close()

        # 延迟退出，确保UI操作完成
        QTimer.singleShot(100, self.force_exit)

    def force_exit(self):
        """强制退出程序"""
        QApplication.instance().quit()

    def cleanup(self):
        """清理资源"""
        # 清理翻译面板
        if hasattr(self, 'translation_panel') and self.translation_panel:
            try:
                self.translation_panel.hide()
                self.translation_panel.deleteLater()
            except:
                pass
            
        # 清理提示标签
        if hasattr(self, 'tip_label') and self.tip_label:
            try:
                self.tip_label.hide()
                self.tip_label.deleteLater()
            except:
                pass
            
    def mousePressEvent(self, event: QMouseEvent):
        """鼠标按下开始选区"""
        if not self.is_in_selection_mode:
            return
            
        if event.button() == Qt.MouseButton.LeftButton:
            self.selection_start = event.position().toPoint()
            self.selection_end = self.selection_start
            self.is_selecting = True
            self.tip_label.hide()
            self.update()
            
    def mouseMoveEvent(self, event: QMouseEvent):
        """鼠标移动更新选区"""
        if not self.is_in_selection_mode or not self.is_selecting:
            return
            
        self.selection_end = event.position().toPoint()
        self.update()
            
    def mouseReleaseEvent(self, event: QMouseEvent):
        """鼠标释放完成选区"""
        if not self.is_in_selection_mode:
            return
            
        if event.button() == Qt.MouseButton.LeftButton and self.is_selecting:
            self.selection_end = event.position().toPoint()
            self.is_selecting = False
            
            # 创建选区矩形
            x1 = min(self.selection_start.x(), self.selection_end.x())
            y1 = min(self.selection_start.y(), self.selection_end.y())
            x2 = max(self.selection_start.x(), self.selection_end.x())
            y2 = max(self.selection_start.y(), self.selection_end.y())
            
            # 确保选区有最小尺寸
            width = max(x2 - x1, 50)
            height = max(y2 - y1, 20)
            
            self.current_selection = QRect(x1, y1, width, height)
            
            # 发送选区信号
            self.selection_changed.emit(self.current_selection)
            
            # 显示翻译面板在选区右侧
            self.show_translation_panel()
            
            # 自动退出选择模式，保留翻译框
            QApplication.instance().processEvents()
            self.hide_selection_mode()
            
    def show_translation_panel(self):
        """显示翻译面板在选区右侧"""
        if self.current_selection:
            panel_x = self.current_selection.right() + 15
            panel_y = self.current_selection.top()
            
            # 确保面板不会超出屏幕
            screen_rect = self.screen().geometry()
            if panel_x + self.translation_panel.width() > screen_rect.right():
                panel_x = self.current_selection.left() - self.translation_panel.width() - 15
            
            if panel_y + self.translation_panel.height() > screen_rect.bottom():
                panel_y = screen_rect.bottom() - self.translation_panel.height() - 15
                
            if panel_y < 0:
                panel_y = 15
                
            self.translation_panel.move(panel_x, panel_y)
            self.translation_panel.show()
            self.translation_panel.raise_()
            
    def update_translation(self, text):
        """更新翻译结果"""
        if hasattr(self, 'translation_panel'):
            self.translation_panel.update_translation(text)
            if not self.translation_panel.isVisible():
                # 如果翻译框还没显示，显示在屏幕中央
                screen_rect = QGuiApplication.primaryScreen().geometry()
                x = (screen_rect.width() - self.translation_panel.width()) // 2
                y = (screen_rect.height() - self.translation_panel.height()) // 2
                self.translation_panel.move(x, y)
                self.translation_panel.show()
            self.translation_panel.raise_()
        
    def paintEvent(self, event):
        """绘制选区和遮罩"""
        if not self.is_in_selection_mode:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 绘制整个屏幕的轻微遮罩
        painter.fillRect(self.rect(), QColor(0, 0, 0, 25))
        
        # 如果有选区，清除选区内的遮罩并绘制边框
        if self.is_selecting and self.selection_start and self.selection_end:
            selection_rect = QRect(self.selection_start, self.selection_end).normalized()
            
            # 清除选区内的遮罩
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            painter.fillRect(selection_rect, Qt.GlobalColor.transparent)
            
            # 恢复合成模式，绘制选区边框
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            painter.setPen(QColor(0, 122, 255, 255))
            painter.drawRect(selection_rect)
            painter.fillRect(selection_rect, QColor(0, 122, 255, 30))
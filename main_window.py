"""
TinyDrop - 基于 TinyPNG API 的轻量级图片压缩工具
极简版本：开箱即用，拖拽即压缩
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox,
    QProgressBar, QApplication, QPushButton, QFrame, QDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QKeyEvent, QDragEnterEvent, QDragMoveEvent, QDropEvent, QColor, QCursor, QIcon, QPainter, QPaintEvent
from pathlib import Path
from typing import List, Tuple
import sys

from config_manager import ConfigManager
from tinypng_client import TinyPNGClient, CompressionResult


class ResultDialog(QDialog):
    """美化的结果弹窗"""

    def __init__(self, parent, title, message):
        super().__init__(parent)
        self.setWindowTitle(title)

        # 设置弹窗图标
        icon_path = get_icon_path()
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.setModal(True)
        self.setFixedSize(280, 160)
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 主容器
        container = QWidget()
        container.setStyleSheet("""
            QWidget {
                background: #2d3436;
                border-radius: 12px;
            }
        """)

        container_layout = QVBoxLayout()
        container_layout.setContentsMargins(20, 16, 20, 16)
        container_layout.setSpacing(12)

        # 标题
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            font-size: 16px;
            font-weight: 600;
            color: #ffffff;
            background: transparent;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(title_label)

        # 分隔线
        line = QLabel()
        line.setFixedHeight(1)
        line.setStyleSheet("background: rgba(255, 255, 255, 0.1);")
        container_layout.addWidget(line)

        # 内容
        content_label = QLabel(message)
        content_label.setStyleSheet("""
            font-size: 13px;
            color: #dfe6e9;
            background: transparent;
            line-height: 1.6;
        """)
        content_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(content_label)

        # 确定按钮
        ok_btn = QPushButton("确定")
        ok_btn.setFixedHeight(32)
        ok_btn.setStyleSheet("""
            QPushButton {
                background: #667eea;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background: #5568d3;
            }
        """)
        ok_btn.clicked.connect(self.accept)
        container_layout.addWidget(ok_btn)

        container.setLayout(container_layout)
        layout.addWidget(container)
        self.setLayout(layout)

    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor(70, 70, 90))
        painter.setBrush(QColor(45, 52, 54))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 12, 12)


def get_icon_path():
    """获取图标文件路径"""
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).parent / "icon.ico"
    else:
        return Path(__file__).parent / "icon.ico"


class TitleButton(QPushButton):
    """标题栏按钮"""
    def __init__(self, text, tooltip, is_close=False, parent=None):
        super().__init__(text, parent)
        self.setFixedSize(30, 24)
        self.setToolTip(tooltip)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        if is_close:
            self.setObjectName("closeBtn")


class TitleBar(QWidget):
    """自定义标题栏"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(32)

        layout = QHBoxLayout()
        layout.setContentsMargins(12, 0, 8, 0)
        layout.setSpacing(0)

        self.title_label = QLabel("TinyDrop")
        self.title_label.setStyleSheet("""
            font-size: 11px;
            color: rgba(255, 255, 255, 180);
            background: transparent;
        """)
        layout.addWidget(self.title_label)
        layout.addStretch()

        self.min_btn = TitleButton("─", "最小化", False, self)
        self.min_btn.clicked.connect(self.parent().showMinimized)
        layout.addWidget(self.min_btn)

        self.close_btn = TitleButton("✕", "关闭", True, self)
        self.close_btn.clicked.connect(self.parent().close)
        layout.addWidget(self.close_btn)

        self.setLayout(layout)

        self.setStyleSheet("""
            TitleButton {
                background: transparent;
                border: none;
                color: rgba(255, 255, 255, 140);
                font-size: 13px;
                border-radius: 3px;
            }
            TitleButton:hover {
                background: rgba(255, 255, 255, 0.08);
                color: rgba(255, 255, 255, 200);
            }
            TitleButton#closeBtn:hover {
                background: #e81123;
                color: white;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.parent().drag_position = event.globalPosition().toPoint() - self.parent().frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.parent().move(event.globalPosition().toPoint() - self.parent().drag_position)
            event.accept()


class MainWindow(QWidget):
    """主窗口"""
    def __init__(self, cli_files: List[Path] = None, cli_overwrite: bool = False):
        super().__init__()
        self.config = ConfigManager()
        self.client = None
        self.is_ctrl_pressed = False
        self.worker = None
        self.cli_files = cli_files or []
        self.cli_overwrite = cli_overwrite
        self._init_ui()
        self._init_client()

        if self.cli_files:
            QTimer.singleShot(100, self._process_cli_files)

    def _init_ui(self):
        self.setWindowTitle("TinyDrop")
        self.setFixedSize(200, 220)
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint)
        self.setAcceptDrops(True)

        icon_path = get_icon_path()
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        # 主布局
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 标题栏
        self.title_bar = TitleBar(self)
        layout.addWidget(self.title_bar)

        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFixedHeight(1)
        separator.setStyleSheet("background: rgba(255, 255, 255, 0.08);")
        layout.addWidget(separator)

        # 内容区域
        content = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(16, 12, 16, 12)
        content_layout.setSpacing(8)

        # Icon
        self.icon_label = QLabel("🐼")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("""
            font-size: 38px;
            background: transparent;
        """)
        content_layout.addWidget(self.icon_label)

        # 状态文字
        self.status_label = QLabel("拖拽图片到这里进行压缩")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("""
            font-size: 13px;
            color: rgba(255, 255, 255, 150);
            background: transparent;
        """)
        content_layout.addWidget(self.status_label)

        # 提示文字
        self.hint_label = QLabel("按住 Ctrl 替换原图")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_label.setStyleSheet("""
            font-size: 10px;
            color: rgba(255, 255, 255, 70);
            background: transparent;
        """)
        content_layout.addWidget(self.hint_label)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(3)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: rgba(255, 255, 255, 0.1);
                border: none;
                border-radius: 1px;
            }
            QProgressBar::chunk {
                background: #667eea;
                border-radius: 1px;
            }
        """)
        content_layout.addWidget(self.progress_bar)

        # 额度显示
        self.quota_label = QLabel("本月 --/500")
        self.quota_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.quota_label.setStyleSheet("""
            font-size: 11px;
            color: rgba(255, 255, 255, 90);
            background: transparent;
        """)
        content_layout.addWidget(self.quota_label)

        content.setLayout(content_layout)
        layout.addWidget(content)
        self.setLayout(layout)

        self.setStyleSheet("background: #1a1a2e;")

    def paintEvent(self, event: QPaintEvent):
        """绘制圆角边框"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor(50, 50, 70))
        painter.setBrush(QColor(26, 26, 46))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 10, 10)

    def _init_client(self):
        if self.config.is_api_key_configured():
            self.client = TinyPNGClient(self.config.api_key)
            self._update_quota()

    def _update_quota(self):
        if self.client:
            used, total = self.client.get_quota_info()
            # 处理 None 的情况
            if used is None:
                used = 0
            self.quota_label.setText(f"本月 {used}/{total}")

    def _process_cli_files(self):
        if self.cli_files:
            # 如果没有指定模式，弹出对话框让用户选择
            if not self.cli_overwrite:
                self._show_mode_selection_dialog()
            else:
                self._process_files(self.cli_files, True)

    def _show_mode_selection_dialog(self):
        """显示模式选择对话框"""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QLabel

        dialog = QDialog(self)
        dialog.setWindowTitle("选择处理模式")
        dialog.setModal(True)
        dialog.setFixedSize(260, 120)
        dialog.setStyleSheet("background: #1a1a2e;")

        # 设置弹窗图标
        icon_path = get_icon_path()
        if icon_path.exists():
            dialog.setWindowIcon(QIcon(str(icon_path)))

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(12)

        # 提示文字
        info = QLabel(f"检测到 {len(self.cli_files)} 个文件\n\n请选择处理模式：")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setStyleSheet("color: #ffffff; font-size: 10px;")
        layout.addWidget(info)

        # 按钮容器
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        # 副本模式按钮
        copy_btn = QPushButton("生成副本")
        copy_btn.setFixedHeight(30)
        copy_btn.setStyleSheet("""
            QPushButton {
                background: #667eea;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #5568d3;
            }
        """)
        copy_btn.clicked.connect(lambda: self._on_mode_selected(False, dialog))
        btn_layout.addWidget(copy_btn)

        # 覆盖模式按钮
        overwrite_btn = QPushButton("替换原图")
        overwrite_btn.setFixedHeight(30)
        overwrite_btn.setStyleSheet("""
            QPushButton {
                background: #e74c3c;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 10px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #c0392b;
            }
        """)
        overwrite_btn.clicked.connect(lambda: self._on_mode_selected(True, dialog))
        btn_layout.addWidget(overwrite_btn)

        layout.addLayout(btn_layout)
        dialog.setLayout(layout)

        # 居中显示
        if self.parent():
            parent_geo = self.parent().geometry()
            dialog.move(
                parent_geo.center().x() - dialog.width() // 2,
                parent_geo.center().y() - dialog.height() // 2
            )

        dialog.exec()

    def _on_mode_selected(self, overwrite: bool, dialog: QDialog):
        """用户选择了模式"""
        dialog.accept()
        self._process_files(self.cli_files, overwrite)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key.Key_Control:
            self.is_ctrl_pressed = True
            self.status_label.setText("替换原图模式")
            self.status_label.setStyleSheet("""
                font-size: 13px;
                color: rgba(231, 76, 60, 200);
                background: transparent;
            """)

    def keyReleaseEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key.Key_Control:
            self.is_ctrl_pressed = False
            self.status_label.setText("拖拽图片到这里进行压缩")
            self.status_label.setStyleSheet("""
                font-size: 13px;
                color: rgba(255, 255, 255, 150);
                background: transparent;
            """)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            if self.is_ctrl_pressed:
                self.status_label.setText("松开替换原图")
            else:
                self.status_label.setText("松开生成副本")

    def dragMoveEvent(self, event: QDragMoveEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragLeaveEvent(self, event):
        if self.is_ctrl_pressed:
            self.status_label.setText("替换原图模式")
            self.status_label.setStyleSheet("font-size: 13px; color: rgba(231, 76, 60, 200); background: transparent;")
        else:
            self.status_label.setText("拖拽图片到这里进行压缩")
            self.status_label.setStyleSheet("font-size: 13px; color: rgba(255, 255, 255, 150); background: transparent;")

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            files = self._parse_dropped_files(event.mimeData().urls())
            if files:
                # 检测拖拽时是否按住了 Ctrl 键（使用 QApplication 的键盘状态）
                modifiers = QApplication.keyboardModifiers()
                ctrl_pressed = modifiers & Qt.KeyboardModifier.ControlModifier
                self._process_files(files, ctrl_pressed)

    def _parse_dropped_files(self, urls) -> List[Path]:
        files = []
        for url in urls:
            path = Path(url.toLocalFile())
            if path.is_file() and TinyPNGClient.is_supported_file(path):
                files.append(path)
            elif path.is_dir():
                for item in path.rglob("*"):
                    if item.is_file() and TinyPNGClient.is_supported_file(item):
                        files.append(item)
        return files

    def _process_files(self, files: List[Path], ctrl_pressed: bool = False):
        if not self.client:
            QMessageBox.warning(self, "错误", "API Key 未配置")
            return

        mode = "overwrite" if ctrl_pressed else "copy"
        self.worker = CompressionWorker(files, self.client, mode)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)
        self.worker.start()
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, len(files))

    def _on_progress(self, current: int, total: int, filename: str):
        self.progress_bar.setValue(current)
        self.status_label.setText(f"压缩中 {current}/{total}")

    def _on_finished(self, results: List[CompressionResult]):
        self.progress_bar.setVisible(False)
        success_count = sum(1 for r in results if r.success)
        total_saved = sum(r.saved_bytes for r in results if r.success)
        self._update_quota()

        # 延迟恢复状态
        QTimer.singleShot(2000, self._reset_status)

        # 显示美化结果弹窗
        mode = "替换原图" if self.is_ctrl_pressed else "生成副本"
        message = f"{mode}\n\n成功: {success_count}/{len(results)}"
        if success_count > 0:
            saved_mb = total_saved / 1024 / 1024
            message += f"\n节省: {saved_mb:.2f} MB"

        # 如果有失败，添加错误信息
        if success_count < len(results):
            failed_results = [r for r in results if not r.success]
            if failed_results:
                message += f"\n\n失败原因:\n{failed_results[0].error_message}"

        if success_count == len(results):
            self.status_label.setText("完成 ✓")
            ResultDialog(self, "压缩完成", message).exec()
            QTimer.singleShot(500, self.close)
        elif success_count > 0:
            self.status_label.setText(f"完成 {success_count}/{len(results)}")
            ResultDialog(self, "部分完成", message).exec()
            QTimer.singleShot(500, self.close)
        else:
            self.status_label.setText("失败 ✗")
            ResultDialog(self, "压缩失败", message).exec()

    def _reset_status(self):
        """重置状态文字"""
        self.status_label.setText("拖拽图片到这里进行压缩")
        self.status_label.setStyleSheet("""
            font-size: 13px;
            color: rgba(255, 255, 255, 150);
            background: transparent;
        """)

    def _on_error(self, error_message: str):
        self.progress_bar.setVisible(False)
        self.status_label.setText("错误 ✗")
        QTimer.singleShot(2000, self._reset_status)
        ResultDialog(self, "错误", f"压缩失败\n\n{error_message}").exec()


class CompressionWorker(QThread):
    """后台压缩任务线程"""
    progress = pyqtSignal(int, int, str)
    finished = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, files: List[Path], client: TinyPNGClient, mode: str):
        super().__init__()
        self.files = files
        self.client = client
        self.mode = mode

    def run(self):
        results = []
        for i, file_path in enumerate(self.files):
            self.progress.emit(i + 1, len(self.files), file_path.name)
            if self.mode == 'copy':
                output_path = file_path.with_stem(f"{file_path.stem}_min")
            else:
                output_path = file_path.with_stem(f"{file_path.stem}_temp_tinypng")

            result = self.client.compress_file(file_path, output_path)
            result.file_path = file_path
            result.output_path = output_path

            if self.mode == 'overwrite' and result.success:
                import send2trash
                try:
                    send2trash.send2trash(str(file_path))
                    output_path.rename(file_path)
                    result.output_path = file_path
                except Exception as e:
                    result.success = False
                    result.error_message = f"文件替换失败: {str(e)}"
                    if output_path.exists():
                        output_path.unlink()
            results.append(result)
        self.finished.emit(results)


def parse_cli_files(args: List[str]) -> Tuple[List[Path], bool]:
    """解析命令行传入的文件路径和模式"""
    files = []
    overwrite_mode = False

    for arg in args:
        if arg == "--overwrite":
            overwrite_mode = True
            continue

        path = Path(arg)
        if path.exists():
            if path.is_file() and TinyPNGClient.is_supported_file(path):
                files.append(path)
            elif path.is_dir():
                for item in path.rglob("*"):
                    if item.is_file() and TinyPNGClient.is_supported_file(item):
                        files.append(item)
    return files, overwrite_mode


def main():
    app = QApplication(sys.argv)
    app.setApplicationDisplayName("TinyDrop")
    app.setApplicationName("TinyDrop")
    app.setOrganizationName("TinyDrop")
    app.setDesktopFileName("TinyDrop")

    icon_path = get_icon_path()
    if icon_path.exists():
        icon = QIcon(str(icon_path))
        app.setWindowIcon(icon)

    cli_files, cli_overwrite = parse_cli_files(sys.argv[1:])

    window = MainWindow(cli_files, cli_overwrite)
    if icon_path.exists():
        window.setWindowIcon(icon)
        # Also set icon for the window instance
        window.setProperty("_q_icon", icon)
    window.show()

    # Force update of window icon
    if icon_path.exists():
        app.setWindowIcon(icon)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

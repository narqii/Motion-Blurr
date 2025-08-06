from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel, QVBoxLayout, 
                            QWidget, QMessageBox, QProgressBar, QPushButton, 
                            QFileDialog, QSlider, QHBoxLayout, QSizePolicy)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QDragEnterEvent, QDropEvent, QFont, QPalette, QColor, QIcon
import sys
from pathlib import Path
from processor import VideoProcessor

#MIT License

#Copyright (c) 2025 Narqi

#Permission is hereby granted, free of charge, to any person obtaining a copy
#of this software and associated documentation files (the "Software"), to deal
#in the Software without restriction, including without limitation the rights
#to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
#copies of the Software, and to permit persons to whom the Software is
#furnished to do so, subject to the following conditions:

#The above copyright notice and this permission notice shall be included in all
#copies or substantial portions of the Software.

#THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
#AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
#LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
#OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
#SOFTWARE.

class ProcessingThread(QThread):
    progress_updated = pyqtSignal(int)
    finished = pyqtSignal(bool, str)

    def __init__(self, input_path, output_path, blend_strength):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.blend_strength = blend_strength

    def run(self):
        success, message = VideoProcessor.apply_motion_blur(
            input_path=self.input_path,
            output_path=self.output_path,
            frame_blend=self.blend_strength,
            progress_callback=lambda p: self.progress_updated.emit(p)
        )
        self.finished.emit(success, message)

class CustomTitleBar(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.setFixedHeight(40)
        self.setStyleSheet("background-color: #0a0a0a; border-bottom: 1px solid #333;")
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(10)
        
        # Icon implementation that WILL work
        self.icon_label = QLabel()
        
        # Method 1: Direct pixmap load
        try:
            from PyQt5.QtGui import QPixmap
            pixmap = QPixmap('app_icon.ico')
            if not pixmap.isNull():
                self.icon_label.setPixmap(pixmap.scaled(20, 20, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            else:
                # Method 2: QIcon fallback
                icon = QIcon('app_icon.ico')
                if not icon.isNull():
                    self.icon_label.setPixmap(icon.pixmap(20, 20))
                else:
                    # Method 3: Resource system fallback
                    icon = QIcon.fromTheme('application-icon', QIcon('app_icon.ico'))
                    self.icon_label.setPixmap(icon.pixmap(20, 20))
        except Exception as e:
            print(f"Icon loading error: {e}")
            # Final fallback - emoji
            self.icon_label.setText("🎬")
            self.icon_label.setStyleSheet("color: white; font-size: 16px;")
        
        self.icon_label.setStyleSheet("margin-left: 5px;")
        layout.addWidget(self.icon_label)
        
        # Rest of your title bar code...
        self.title = QLabel("Narqi's Motion Blur")
        self.title.setFont(QFont("Montserrat", 10, QFont.Bold))
        self.title.setStyleSheet("color: white;")
        layout.addWidget(self.title)
        
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout.addWidget(spacer)

        self.minimize_btn = QPushButton("—")
        self.minimize_btn.setFixedSize(25, 25)
        self.minimize_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: white;
                border: none;
                font-size: 16px;
            }
            QPushButton:hover {
                background: #333;
            }
        """)
        self.minimize_btn.clicked.connect(self.parent.showMinimized)
        layout.addWidget(self.minimize_btn)
        
        self.close_btn = QPushButton("✕")
        self.close_btn.setFixedSize(25, 25)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: white;
                border: none;
                font-size: 16px;
            }
            QPushButton:hover {
                background: #e81123;
            }
        """)
        self.close_btn.clicked.connect(self.parent.close)
        layout.addWidget(self.close_btn)

class MotionBlurApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setup_ui()
        self.blur_strength = 5
        self.drag_pos = None
        
    def setup_ui(self):
        self.setWindowTitle("Narqi's Motion Blur")
        self.setFixedSize(600, 440) 
        self.setWindowIcon(QIcon('app_icon.ico'))  
        
        self.setAcceptDrops(True)
        
        self.title_bar = CustomTitleBar(self)
        
        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #0a0a0a;")
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        main_layout.addWidget(self.title_bar)
        
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(30, 20, 30, 30)
        content_layout.setSpacing(20)
        
        title = QLabel("Narqi's Motion Blur")
        title.setFont(QFont("Montserrat", 18, QFont.Bold))
        title.setStyleSheet("color: white;")
        title.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(title)

        self.drop_zone = QLabel("Drag & Drop Video Here")
        self.drop_zone.setFont(QFont("Open Sans", 12))
        self.drop_zone.setAlignment(Qt.AlignCenter)
        self.drop_zone.setStyleSheet("""
            QLabel {
                border: 2px dashed #444;
                border-radius: 12px;
                padding: 60px 20px;
                color: #aaa;
                background-color: #111;
            }
            QLabel[active="true"] {
                border-color: #fff;
                color: #fff;
            }
        """)
        self.drop_zone.setProperty("active", False)
        content_layout.addWidget(self.drop_zone)

        slider_layout = QHBoxLayout()
        slider_layout.setSpacing(15)
        
        slider_label = QLabel("Blur Strength:")
        slider_label.setFont(QFont("Open Sans", 10))
        slider_label.setStyleSheet("color: white;")
        slider_layout.addWidget(slider_label)

        self.blur_slider = QSlider(Qt.Horizontal)
        self.blur_slider.setRange(2, 30)
        self.blur_slider.setValue(5)
        self.blur_slider.setStyleSheet("""
            QSlider {
                height: 20px;
            }
            QSlider::groove:horizontal {
                background: #333;
                height: 4px;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: white;
                width: 16px;
                height: 16px;
                margin: -6px 0;
                border-radius: 8px;
            }
            QSlider::sub-page:horizontal {
                background: white;
            }
        """)
        self.blur_slider.valueChanged.connect(self.update_blur_strength)
        slider_layout.addWidget(self.blur_slider)

        self.blur_value = QLabel("5")
        self.blur_value.setFont(QFont("Open Sans", 10, QFont.Bold))
        self.blur_value.setStyleSheet("color: white; min-width: 30px;")
        self.blur_value.setAlignment(Qt.AlignRight)
        slider_layout.addWidget(self.blur_value)

        content_layout.addLayout(slider_layout)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        self.browse_btn = QPushButton("Browse Files")
        self.browse_btn.setFont(QFont("Open Sans", 11))
        self.browse_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a1a;
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 6px;
                min-width: 120px;
            }
            QPushButton:hover {
                background: #2a2a2a;
            }
            QPushButton:pressed {
                background: white;
                color: black;
            }
        """)
        self.browse_btn.clicked.connect(self.browse_files)
        button_layout.addWidget(self.browse_btn)

        self.process_btn = QPushButton("Process Video")
        self.process_btn.setFont(QFont("Open Sans", 11))
        self.process_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a1a;
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 6px;
                min-width: 120px;
            }
            QPushButton:hover {
                background: #2a2a2a;
            }
            QPushButton:pressed {
                background: white;
                color: black;
            }
            QPushButton:disabled {
                background: #0a0a0a;
                color: #555;
            }
        """)
        self.process_btn.setEnabled(False)
        self.process_btn.clicked.connect(self.process_video)
        button_layout.addWidget(self.process_btn)

        content_layout.addLayout(button_layout)

        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar {
                background: #111;
                border-radius: 6px;
                height: 12px;
            }
            QProgressBar::chunk {
                background: white;
                border-radius: 6px;
            }
        """)
        self.progress.hide()
        content_layout.addWidget(self.progress)
        
        main_layout.addLayout(content_layout)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPos()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.drag_pos and event.buttons() == Qt.LeftButton:
            self.move(self.pos() + event.globalPos() - self.drag_pos)
            self.drag_pos = event.globalPos()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = None

    def update_blur_strength(self, value):
        self.blur_strength = value
        self.blur_value.setText(str(value))

    def browse_files(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select Video", "", "Videos (*.mp4 *.avi *.mov)"
        )
        if file:
            self.prepare_processing(file)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if len(urls) == 1 and urls[0].isLocalFile():
                file = urls[0].toLocalFile()
                if file.lower().endswith(('.mp4', '.avi', '.mov')):
                    event.acceptProposedAction()
                    self.drop_zone.setProperty("active", True)
                    self.drop_zone.style().polish(self.drop_zone)

    def dragLeaveEvent(self, event):
        self.drop_zone.setProperty("active", False)
        self.drop_zone.style().polish(self.drop_zone)

    def dropEvent(self, event: QDropEvent):
        self.drop_zone.setProperty("active", False)
        self.drop_zone.style().polish(self.drop_zone)
        
        file = event.mimeData().urls()[0].toLocalFile()
        self.prepare_processing(file)

    def prepare_processing(self, file_path):
        self.current_file = file_path
        self.drop_zone.setText(f"Ready to process:\n{Path(file_path).name}")
        self.drop_zone.setStyleSheet(self.drop_zone.styleSheet().replace("#aaa", "#fff"))
        self.process_btn.setEnabled(True)

    def process_video(self):
        if not hasattr(self, 'current_file'):
            return
            
        input_path = self.current_file
        output_path = VideoProcessor.generate_output_path(input_path)
        
        if Path(output_path).exists():
            reply = QMessageBox.question(
                self, "File Exists", "Overwrite existing file?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.No:
                return

        self.progress.setValue(0)
        self.progress.show()
        self.process_btn.setEnabled(False)

        self.thread = ProcessingThread(input_path, output_path, self.blur_strength)
        self.thread.progress_updated.connect(self.progress.setValue)
        self.thread.finished.connect(self.on_processing_complete)
        self.thread.start()

    def on_processing_complete(self, success, message):
        self.progress.hide()
        if success:
            QMessageBox.information(self, "Success", f"Video saved to:\n{message}")
        else:
            QMessageBox.critical(self, "Error", f"Failed:\n{message}")
        
        self.drop_zone.setText("Drag & Drop Video Here")
        self.drop_zone.setStyleSheet(self.drop_zone.styleSheet().replace("#fff", "#aaa"))
        self.process_btn.setEnabled(False)

def run_app():
    app = QApplication(sys.argv)
    
    font = QFont("Open Sans", 10)
    app.setFont(font)
    
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(10, 10, 10))
    palette.setColor(QPalette.WindowText, Qt.white)
    palette.setColor(QPalette.Button, QColor(30, 30, 30))
    palette.setColor(QPalette.ButtonText, Qt.white)
    palette.setColor(QPalette.Highlight, QColor(255, 255, 255))
    app.setPalette(palette)
    
    window = MotionBlurApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    run_app()
import sys
import os
import time
import zlib
import serial
import serial.tools.list_ports


#checking

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QPushButton,
    QLabel, QTextEdit, QVBoxLayout, QWidget,
    QProgressBar, QHBoxLayout
)
from PyQt6.QtCore import QThread, pyqtSignal


# ==========================================================
# Safe Base Path (Works for Script + EXE --onefile)
# ==========================================================

def get_base_path():
    if getattr(sys, 'frozen', False):
        # Running as EXE
        return os.path.dirname(sys.executable)
    else:
        # Running as normal Python script
        return os.path.dirname(os.path.abspath(__file__))


# ==========================================================
# Flash Worker Thread
# ==========================================================

class FlashWorker(QThread):
    progress_signal = pyqtSignal(int)
    log_signal = pyqtSignal(str)
    result_signal = pyqtSignal(bool)

    def __init__(self, bin_path):
        super().__init__()
        self.bin_path = bin_path

    def auto_detect_port(self):
        ports = serial.tools.list_ports.comports()
        for port in ports:
            if "USB" in port.description or "Serial" in port.description:
                return port.device
        return None

    def run(self):
        try:
            self.log_signal.emit("Searching for device...")

            port = self.auto_detect_port()
            if not port:
                self.log_signal.emit("No COM port found.")
                self.result_signal.emit(False)
                return

            self.log_signal.emit(f"Found device on {port}")
            ser = serial.Serial(port, 115200, timeout=2)
            time.sleep(2)

            # -----------------------------
            # Bootloader Handshake
            # -----------------------------
            self.log_signal.emit("Sending handshake...")
            ser.write(b"HELLO")
            response = ser.read(2)

            if response != b"OK":
                self.log_signal.emit("Bootloader not responding!")
                ser.close()
                self.result_signal.emit(False)
                return

            self.log_signal.emit("Bootloader connected!")

            # -----------------------------
            # Read Firmware
            # -----------------------------
            with open(self.bin_path, "rb") as f:
                firmware = f.read()

            total_size = len(firmware)
            chunk_size = 256

            self.log_signal.emit(f"Firmware size: {total_size} bytes")

            # -----------------------------
            # Send Firmware
            # -----------------------------
            for i in range(0, total_size, chunk_size):
                chunk = firmware[i:i + chunk_size]
                ser.write(chunk)

                progress = int((i / total_size) * 100)
                self.progress_signal.emit(progress)

            self.progress_signal.emit(100)
            self.log_signal.emit("Firmware transfer complete.")

            # -----------------------------
            # CRC Verification
            # -----------------------------
            crc = zlib.crc32(firmware)
            crc_bytes = crc.to_bytes(4, byteorder='big')

            self.log_signal.emit(f"Sending CRC: {hex(crc)}")
            ser.write(crc_bytes)

            verify_response = ser.read(7)

            if verify_response == b"SUCCESS":
                self.log_signal.emit("CRC Verified!")
                ser.close()
                self.result_signal.emit(True)
            else:
                self.log_signal.emit("CRC Failed!")
                ser.close()
                self.result_signal.emit(False)

        except Exception as e:
            self.log_signal.emit(f"Error: {str(e)}")
            self.result_signal.emit(False)


# ==========================================================
# Main Window
# ==========================================================

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MCU Firmware Flasher")
        self.setGeometry(200, 200, 500, 400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Flash Button
        self.flash_button = QPushButton("Flash Firmware")
        self.flash_button.clicked.connect(self.start_flash)
        layout.addWidget(self.flash_button)

        # Progress Bar
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)

        # Status LED + Label
        status_layout = QHBoxLayout()

        self.led = QLabel()
        self.led.setFixedSize(20, 20)
        self.set_led(False)

        self.status_label = QLabel("Idle")

        status_layout.addWidget(self.led)
        status_layout.addWidget(self.status_label)
        layout.addLayout(status_layout)

        # Log Window
        self.log_window = QTextEdit()
        self.log_window.setReadOnly(True)
        layout.addWidget(self.log_window)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def set_led(self, success):
        if success:
            self.led.setStyleSheet(
                "background-color: green; border-radius: 10px;"
            )
        else:
            self.led.setStyleSheet(
                "background-color: red; border-radius: 10px;"
            )

    def log(self, message):
        self.log_window.append(message)

    def start_flash(self):
        self.flash_button.setEnabled(False)
        self.set_led(False)
        self.status_label.setText("Flashing...")
        self.progress_bar.setValue(0)
        self.log_window.clear()

        # ✅ Correct firmware path (Works in EXE)
        bin_path = os.path.join(get_base_path(), "firmware.bin")

        self.log(f"Looking for firmware at:")
        self.log(bin_path)

        if not os.path.exists(bin_path):
            self.log("Firmware file not found!")
            self.flash_button.setEnabled(True)
            return

        self.worker = FlashWorker(bin_path)
        self.worker.progress_signal.connect(self.progress_bar.setValue)
        self.worker.log_signal.connect(self.log)
        self.worker.result_signal.connect(self.flash_finished)
        self.worker.start()

    def flash_finished(self, success):
        if success:
            self.status_label.setText("Flashed Successfully")
            self.set_led(True)
        else:
            self.status_label.setText("Flash Failed")
            self.set_led(False)

        self.flash_button.setEnabled(True)


# ==========================================================
# Run Application
# ==========================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

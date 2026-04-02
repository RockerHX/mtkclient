#!/usr/bin/env python3
# MTK Flash Client (c) B.Kerler, G.Kreileman 2021.
# Licensed under GPLv3 License
import sys
import time
import threading
import logging
import ctypes
from unittest import mock
from functools import partial
from PySide6.QtCore import Qt, QVariantAnimation, Signal, QObject, QSize, QTranslator, QLocale, QLibraryInfo, \
    Slot, QCoreApplication
from PySide6.QtGui import QTextOption, QPixmap, QTransform, QIcon, QAction
from PySide6.QtWidgets import QMainWindow, QApplication, QWidget, QCheckBox, QVBoxLayout, QHBoxLayout, QLineEdit, \
    QPushButton, QDialog, QListWidgetItem, QListWidget, QPlainTextEdit

from mtkclient.Library.mtk_class import Mtk
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.Partitions.gpt import GptSettings
from mtkclient.Library.mtk_main import Main
from mtkclient.config.mtk_config import MtkConfig

from mtkclient.gui.readFlashPartitions import ReadFlashWindow
from mtkclient.gui.writeFlashPartitions import WriteFlashWindow
from mtkclient.gui.eraseFlashPartitions import EraseFlashWindow
from mtkclient.gui.toolsMenu import generateKeysMenu, UnlockMenu
from mtkclient.gui.toolkit import asyncThread, trap_exc_during_debug, convert_size, CheckBox, FDialog, TimeEstim
from mtkclient.config.payloads import PathConfig
from mtkclient.gui.main_gui import Ui_MainWindow
from mtkclient.gui.themes import DARK_THEME, LIGHT_THEME
import os
import serial.tools.list_ports


lock = threading.Lock()

os.environ['QT_MAC_WANTS_LAYER'] = '1'  # This fixes a bug in pyside2 on MacOS Big Sur
# TO do Move all GUI modifications to signals!
# install exception hook: without this, uncaught exception would cause application to exit
sys.excepthook = trap_exc_during_debug

# Initiate MTK classes
variables = mock.Mock()
variables.cmd = "stage"
variables.debugmode = True
path = PathConfig()
# if sys.platform.startswith('darwin'):
#    config.ptype = "kamakiri" #Temp for Mac testing
MtkTool = Main(variables)

class SerialPortDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Serial Port")
        self.resize(400, 300)

        self.selected_port = ""

        self.init_ui()
        self.refresh_ports()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # List of serial ports
        self.port_list = QListWidget()
        self.port_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        layout.addWidget(self.port_list)

        # Buttons
        button_layout = QHBoxLayout()

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.refresh_ports)
        button_layout.addWidget(self.refresh_button)

        button_layout.addStretch()

        self.ok_button = QPushButton("OK")
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)

        layout.addLayout(button_layout)

        # Enable OK button only when a port is selected
        self.port_list.itemSelectionChanged.connect(self.update_ok_button)
        self.ok_button.setDefault(True)

    def refresh_ports(self):
        self.port_list.clear()
        ports = serial.tools.list_ports.comports()

        if not ports:
            item = QListWidgetItem("No serial ports found")
            item.setFlags(Qt.ItemFlag.NoItemFlags)  # Make it unselectable
            self.port_list.addItem(item)
            self.ok_button.setEnabled(False)
            return

        for port in sorted(ports, key=lambda x: x.device):
            # Show device name and description
            display_text = f"{port.device}"
            if port.description and port.description != "n/a":
                display_text += f" - {port.description}"
            if port.manufacturer:
                display_text += f" ({port.manufacturer})"

            item = QListWidgetItem(display_text)
            item.setData(Qt.ItemDataRole.UserRole, port.device)  # Store actual device path
            self.port_list.addItem(item)

        # Select first port by default if available
        if self.port_list.count() > 0:
            self.port_list.setCurrentRow(0)

        self.update_ok_button()

    def update_ok_button(self):
        has_selection = self.port_list.currentItem() is not None and \
                        self.port_list.currentItem().data(Qt.ItemDataRole.UserRole) is not None
        self.ok_button.setEnabled(has_selection)

    def accept(self):
        current_item = self.port_list.currentItem()
        if current_item and current_item.data(Qt.ItemDataRole.UserRole):
            self.selected_port = current_item.data(Qt.ItemDataRole.UserRole)
        super().accept()

    def reject(self):
        self.selected_port = ""
        super().reject()

    @staticmethod
    def get_serial_port(parent=None):
        """
        Static method to show the dialog and return the selected port.
        Returns:
            str: Selected port (e.g., '/dev/ttyUSB0' or 'COM3'), or '' if cancelled/no selection
        """
        dialog = SerialPortDialog(parent)
        result = dialog.exec()
        return dialog.selected_port if result == QDialog.DialogCode.Accepted else ""


class DebugLogDialog(QDialog):
    closed = Signal()

    def closeEvent(self, event):
        self.closed.emit()
        super().closeEvent(event)

class DeviceHandler(QObject):
    sendToLogSignal = Signal(str)
    update_status_text = Signal(str)
    sendToProgressSignal = Signal(object)
    da_handler = None

    def __init__(self, parent, preloader: str = None, loader: str = None, loglevel=logging.INFO, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        config = MtkConfig(loglevel=logging.INFO, gui=self.sendToLogSignal, guiprogress=self.sendToProgressSignal,
                           update_status_text=self.update_status_text)
        config.gpt_settings = GptSettings(gpt_num_part_entries='0', gpt_part_entry_size='0',
                                          gpt_part_entry_start_lba='0')  # This actually sets the right GPT settings..
        config.reconnect = True
        config.uartloglevel = 2
        self.loglevel = logging.DEBUG
        config.loader = loader
        config.preloader = preloader
        config.write_preloader_to_file = False
        self.da_handler = DaHandler(Mtk(config=config, loglevel=logging.INFO), loglevel)


def getDevInfo(thread, parameters):
    loglevel = parameters[0]  # Unused in snippet, but kept
    phone_info = parameters[1]  # Shared dict reference
    _devhandler = parameters[2]

    mtk_class = _devhandler.da_handler.mtk
    da_handler = _devhandler.da_handler
    try:
        if not mtk_class.port.cdc.connect():
            mtk_class.preloader.init()
        else:
            with lock:
                phone_info['cdcInit'] = True
    except Exception as e:
        print(f"Connection exception: {e}")  # Add for debugging; replace with thread.sendToLogSignal if available
        with lock:
            phone_info['cantConnect'] = True
    with lock:
        phone_info['chipset'] = (str(mtk_class.config.chipconfig.name) +
                                 " (" + str(mtk_class.config.chipconfig.description) + ")")
    thread.sendUpdateSignal.emit(phone_info.copy())
    mtk_class = da_handler.connect(mtk_class)
    if mtk_class is None:
        return
    mtk_class = da_handler.configure_da(mtk_class)
    if mtk_class:
        with lock:
            phone_info['daInit'] = True
            phone_info['chipset'] = (str(mtk_class.config.chipconfig.name) +
                                     " (" + str(mtk_class.config.chipconfig.description) + ")")
            if mtk_class.config.is_brom:
                phone_info['bootMode'] = "Bootrom mode"
            elif mtk_class.config.chipconfig.damode:
                phone_info['bootMode'] = "DA mode"
            else:
                phone_info['bootMode'] = "Preloader mode"
        thread.sendUpdateSignal.emit(phone_info.copy())
    else:
        with lock:
            phone_info['cantConnect'] = True
        thread.sendUpdateSignal.emit(phone_info.copy())


def load_translations(application):
    # Load application translations and the QT base translations for the current locale
    locale = QLocale.system()
    translator = QTranslator(application)
    directory = os.path.dirname(__file__)
    lang = f'mtkclient/gui/i18n/{locale.name()}'
    if locale.name() == "en_NL":
        lang = lang.replace("en_NL", "nl_NL")
    # lang = 'mtkclient/gui/i18n/fr_FR'
    # lang = 'mtkclient/gui/i18n/de_DE'
    # lang = 'mtkclient/gui/i18n/en_GB'
    # lang = 'mtkclient/gui/i18n/es_ES'
    if translator.load(lang, directory):
        application.installTranslator(translator)

    translations_path = QLibraryInfo.path(QLibraryInfo.TranslationsPath)
    base_translator = QTranslator(application)
    if base_translator.load(locale, "qtbase", "_", translations_path):
        application.installTranslator(base_translator)


class MainWindow(QMainWindow):
    def __init__(self, thread, app, devhandler:DeviceHandler, phoneInfo, loglevel=logging.INFO, is_dark=False):
        super(MainWindow, self).__init__()
        self.phoneInfo = phoneInfo
        self.loglevel = loglevel
        self.app = app
        self.readpartitionCheckboxes = None
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.fdialog = FDialog(self)
        self.initpixmap()
        self.Status = {}
        self.timeEst = TimeEstim()
        self.timeEstTotal = TimeEstim()
        self.ui.logBox.setWordWrapMode(QTextOption.NoWrap)
        self.ui.menuFile.setEnabled(False)
        self.ui.tabWidget.setHidden(True)
        self.ui.bottomPanel.hide()
        # View menu — always accessible, not gated by device connection
        self.menuView = self.ui.menubar.addMenu("View")
        self.dark_mode_action = QAction("Dark Mode", self, checkable=True)
        self.dark_mode_action.setChecked(is_dark)
        self.dark_mode_action.triggered.connect(self.toggle_dark_mode)
        self.menuView.addAction(self.dark_mode_action)
        self.ui.partProgress.setHidden(True)
        self.ui.fullProgress.setHidden(True)
        self.ui.readDumpGPTCheckbox.setChecked(True)
        self.ui.connectInfo.ui.showdebugbtn.clicked.connect(self.showDebugInfo)
        self.ui.consettingsbtn.clicked.connect(self.selectDaLoader)
        self.ui.consettings2btn.clicked.connect(self.selectPreloader)
        self.ui.iotcheck.clicked.connect(self.selectIoT)
        self.ui.serialportbtn.clicked.connect(self.openserialportdialog)
        self.thread = thread
        self.devhandler = devhandler
        self.readflash = None
        self.daloader = ""
        self.preloader = ""
        self.serialport = ""
        self.last_status_text = ""
        self.device_initialized = False
        self.preconnect_debug_visible = False
        self.shutting_down = False
        self.preconnect_dialog_restore_pos = None
        self.preconnect_dialog_shifted = False
        self.preconnect_dialog_positioning = False
        self.write_preloader_to_file = False
        self.initPreconnectDebugDialog()
        self.updateConnectionSetupSummary()
        self.setConnectionState(
            "waiting",
            self.tr("No phone detected."),
            self.tr("Power off the phone, then connect it with the correct key combination for your device.")
        )
        self.setPreconnectDebugVisible(False)

    def openserialportdialog(self):
        port = SerialPortDialog.get_serial_port()
        if port != "":
            self.serialport = port
            self.devhandler.da_handler.mtk.serialportname = port
            self.updateConnectionSetupSummary()

    def selectIoT(self):
        self.devhandler.da_handler.mtk.config.iot = self.ui.iotcheck.isChecked()
        self.updateConnectionSetupSummary()

    def selectDaLoader(self):
        fname = self.fdialog.open("MTKAllInOneDA.bin")
        if fname is not None:
            if os.path.exists(fname):
                self.daloader = fname
                self.devhandler.da_handler.mtk.config.loader = fname
                self.devhandler.da_handler.mtk.daloader.daconfig.dasetup={}
                self.devhandler.da_handler.mtk.daloader.daconfig.parse_da_loader(fname, self.devhandler.da_handler.mtk.daloader.daconfig.dasetup)
                self.updateConnectionSetupSummary()

    def selectPreloader(self):
        fname = self.fdialog.open("preloader.bin")
        if fname is not None:
            if os.path.exists(fname):
                self.preloader = fname
                self.devhandler.da_handler.mtk.config.preloader_filename = fname
                with open(fname, 'rb') as f:
                    self.devhandler.da_handler.mtk.config.preloader = f.read()
                self.updateConnectionSetupSummary()

    def setPreconnectDebugVisible(self, visible: bool):
        self.preconnect_debug_visible = visible
        self.ui.connectInfo.ui.showdebugbtn.setText(
            self.tr("Hide Debug Log") if visible else self.tr("Show Debug Log")
        )
        if visible:
            if self.preconnectLogDialog.isHidden():
                self.preconnect_dialog_restore_pos = self.pos()
                self.preconnect_dialog_shifted = False
            self.positionPreconnectDebugDialog()
            self.preconnectLogDialog.show()
            self.preconnectLogDialog.raise_()
        else:
            self.preconnectLogDialog.hide()
            self.restoreMainWindowAfterDebugDialog()

    def showDebugInfo(self):
        if self.device_initialized:
            tw = self.ui.tabWidget
            tw.tabBar().show()
            debug_idx = tw.indexOf(self.ui.debugtab)
            for i in range(tw.count()):
                tw.setTabVisible(i, True)
            tw.setCurrentIndex(debug_idx)
            tw.setHidden(False)
            return
        self.setPreconnectDebugVisible(not self.preconnect_debug_visible)

    def initPreconnectDebugDialog(self):
        self.preconnectLogDialog = DebugLogDialog(self, Qt.WindowType.Tool)
        self.preconnectLogDialog.setObjectName("preconnectDebugDialog")
        self.preconnectLogDialog.setWindowTitle(self.tr("Debug Log"))
        self.preconnectLogDialog.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.preconnectLogDialog.setModal(False)
        self.preconnectLogDialog.setMinimumSize(240, 320)
        self.preconnectLogDialog.resize(340, 480)
        layout = QVBoxLayout(self.preconnectLogDialog)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(0)
        self.preconnectLogBox = QPlainTextEdit(self.preconnectLogDialog)
        self.preconnectLogBox.setObjectName("preconnectLogBox")
        self.preconnectLogBox.setReadOnly(True)
        self.preconnectLogBox.setWordWrapMode(QTextOption.NoWrap)
        self.preconnectLogBox.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        layout.addWidget(self.preconnectLogBox)
        self.preconnectLogDialog.closed.connect(self.onPreconnectDebugDialogClosed)
        self.preconnectLogDialog.hide()

    def positionPreconnectDebugDialog(self):
        if self.preconnect_dialog_positioning:
            return
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        self.preconnect_dialog_positioning = True
        try:
            available = screen.availableGeometry()
            margin = 12
            gap = 12
            min_width = 220
            pref_width = 320
            max_width = 380

            top_limit = available.y() + margin
            left_limit = available.x() + margin
            right_limit = available.x() + available.width() - margin
            frame = self.frameGeometry()
            main_width = frame.width()
            main_height = frame.height()
            main_x = frame.x()
            main_y = max(top_limit, min(frame.y(), available.y() + available.height() - main_height - margin))

            usable_height = max(320, min(available.height() - (margin * 2), main_height - 56))
            max_dialog_width = min(max_width, max(min_width, available.width() // 3))
            dialog_width = min(pref_width, max_dialog_width)

            required_right_space = dialog_width + gap
            available_main_x = right_limit - required_right_space - main_width
            target_main_x = max(left_limit, available_main_x)

            if target_main_x < main_x:
                self.move(target_main_x, main_y)
                self.preconnect_dialog_shifted = True
                QApplication.processEvents()
                frame = self.frameGeometry()
                main_x = frame.x()
                main_y = frame.y()

            right_space = right_limit - (main_x + main_width + gap)
            if right_space < min_width:
                dialog_width = max(200, right_space)
            else:
                dialog_width = min(dialog_width, right_space)

            dialog_width = max(200, min(dialog_width, max_dialog_width))
            dialog_height = usable_height
            dialog_x = min(main_x + main_width + gap, right_limit - dialog_width)
            dialog_y = max(top_limit, min(main_y + 44, available.y() + available.height() - dialog_height - margin))

            self.preconnectLogDialog.resize(dialog_width, dialog_height)
            self.preconnectLogDialog.move(dialog_x, dialog_y)
        finally:
            self.preconnect_dialog_positioning = False

    def onPreconnectDebugDialogClosed(self):
        if self.shutting_down:
            return
        self.preconnect_debug_visible = False
        self.restoreMainWindowAfterDebugDialog()
        if not self.device_initialized:
            self.ui.connectInfo.ui.showdebugbtn.setText(self.tr("Show Debug Log"))

    def restoreMainWindowAfterDebugDialog(self):
        if self.preconnect_dialog_shifted and self.preconnect_dialog_restore_pos is not None:
            self.move(self.preconnect_dialog_restore_pos)
        self.preconnect_dialog_restore_pos = None
        self.preconnect_dialog_shifted = False

    def setConnectionState(self, state, headline, detail=None):
        styles = {
            "waiting": ("Waiting For Device", "#153847", "#8fe2ff", "#24586c"),
            "connecting": ("Reading Device Info", "#463610", "#ffd978", "#6d5310"),
            "connected": ("Ready", "#123c33", "#84f1cb", "#1d6252"),
            "error": ("Connection Failed", "#4a1f28", "#ffb1bf", "#7f3140"),
        }
        text, background, foreground, border = styles[state]
        self.ui.connectionModeLabel.setText(self.tr(text))
        self.ui.connectionModeLabel.setStyleSheet(
            "background-color:{bg}; color:{fg}; border:1px solid {border}; "
            "border-radius:14px; padding:4px 12px;".format(
                bg=background,
                fg=foreground,
                border=border,
            )
        )
        self.ui.phoneInfoTextbox.setText(headline)
        if detail is not None:
            self.ui.phoneDebugInfoTextbox.setText(detail)

    def updateConnectionSetupSummary(self):
        preloader = os.path.basename(self.preloader) if self.preloader else self.tr("Auto")
        daloader = os.path.basename(self.daloader) if self.daloader else self.tr("Auto")
        serial_port = self.serialport if self.serialport else self.tr("Auto")
        summary = [
            f"{self.tr('Preloader')}: {preloader}",
            f"{self.tr('DA Loader')}: {daloader}",
            f"{self.tr('Serial Port')}: {serial_port}",
        ]
        if self.ui.iotcheck.isChecked():
            summary.append(self.tr("IoT mode enabled"))
        self.ui.connectionConfigLabel.setText(" | ".join(summary))

    @Slot()
    def updateState(self):
        with lock:
            done_bytes = 0
            curpart_bytes = (
                self.Status)[f"currentPartitionSize{'Done' if 'currentPartitionSizeDone' in self.Status else ''}"]

            if "allPartitions" in self.Status:
                for partition in self.Status["allPartitions"]:
                    if self.Status["allPartitions"][partition]['done'] and partition != self.Status["currentPartition"]:
                        done_bytes = done_bytes + self.Status["allPartitions"][partition]['size']
                done_bytes = curpart_bytes + done_bytes
                total_bytes = self.Status["totalsize"]
                full_percentage_done = int((done_bytes / total_bytes) * 100)
                self.ui.fullProgress.setValue(full_percentage_done)
                timeinfototal = self.timeEstTotal.update(full_percentage_done, 100)
                self.ui.fullProgressText.setText(f"<table width='100%'><tr><td><b>Total:</b> " +
                                                 f"{convert_size(done_bytes)} / {convert_size(total_bytes)}" +
                                                 f"</td><td align='right'>{timeinfototal}" +
                                                 f"{QCoreApplication.translate('main', ' left')}" +
                                                 f"</td></tr></table>")
            else:
                part_bytes = self.Status["currentPartitionSize"]
                done_bytes = self.Status["currentPartitionSizeDone"]
                full_percentage_done = int((done_bytes / part_bytes) * 100)
                self.ui.fullProgress.setValue(full_percentage_done)
                timeinfototal = self.timeEstTotal.update(full_percentage_done, 100)
                self.ui.fullProgressText.setText("<table width='100%'><tr><td><b>Total:</b> " +
                                                 convert_size(done_bytes) + " / " + convert_size(part_bytes) +
                                                 "</td><td align='right'>" +
                                                 timeinfototal + QCoreApplication.translate("main",
                                                                                            " left") + "</td></tr></table>")

            if "currentPartitionSize" in self.Status:
                part_bytes = self.Status["currentPartitionSize"]
                part_done = (curpart_bytes / part_bytes) * 100
                self.ui.partProgress.setValue(part_done)
                timeinfo = self.timeEst.update(curpart_bytes, part_bytes)
                txt = ("<table width='100%'><tr><td><b>Current partition:</b> " + self.Status["currentPartition"] +
                       " (" + convert_size(curpart_bytes) + " / " + convert_size(part_bytes) +
                       ") </td><td align='right'>" +
                       timeinfo + QCoreApplication.translate("main", " left") + "</td></tr></table>")
                self.ui.partProgressText.setText(txt)

    def updateStateAsync(self, toolkit, parameters):
        while not self.Status["done"]:
            # print(self.dumpStatus)
            time.sleep(0.1)
        print("DONE")
        self.ui.readpreloaderbtn.setEnabled(True)
        self.ui.readpartitionsbtn.setEnabled(True)
        self.ui.readboot2btn.setEnabled(True)
        self.ui.readrpmbbtn.setEnabled(True)
        self.ui.readflashbtn.setEnabled(True)

        self.ui.writepartbtn.setEnabled(True)
        self.ui.writeflashbtn.setEnabled(True)
        self.ui.writeboot2btn.setEnabled(True)
        self.ui.writepreloaderbtn.setEnabled(True)
        self.ui.writerpmbbtn.setEnabled(True)

        self.ui.erasepartitionsbtn.setEnabled(True)
        self.ui.eraseboot2btn.setEnabled(True)
        self.ui.erasepreloaderbtn.setEnabled(True)
        self.ui.eraserpmbbtn.setEnabled(True)

    @Slot(object)
    def updateProgress(self, progress):
        try:
            self.Status["currentPartitionSizeDone"] = progress
            self.updateState()
        except Exception as e:
            print(f"Progress update error: {e}")

    def setdevhandler(self, devhandler):
        self.devhandler = devhandler
        devhandler.sendToProgressSignal.connect(self.updateProgress)
        devhandler.update_status_text.connect(self.update_status_text)

    def initread(self):
        self.readflash = ReadFlashWindow(self.ui, self, self.devhandler.da_handler, self.sendToLog)
        self.thread.sendUpdateSignal.connect(self.updateGui)
        self.readflash.enableButtonsSignal.connect(self.enablebuttons)
        self.readflash.disableButtonsSignal.connect(self.disablebuttons)
        self.ui.readpartitionsbtn.clicked.connect(self.readflash.dumpPartition)
        self.ui.readselectallcheckbox.clicked.connect(self.readflash.selectAll)
        self.ui.readpreloaderbtn.clicked.connect(lambda: self.readflash.dumpFlash("boot1"))
        self.ui.readflashbtn.clicked.connect(lambda: self.readflash.dumpFlash("user"))
        self.ui.readrpmbbtn.clicked.connect(lambda: self.readflash.dumpFlash("rpmb"))
        self.ui.readboot2btn.clicked.connect(lambda: self.readflash.dumpFlash("boot2"))

    def initkeys(self):
        self.genkeys = generateKeysMenu(self.ui, self, self.devhandler.da_handler, self.sendToLog)
        self.ui.generatekeybtn.clicked.connect(self.genkeys.generateKeys)
        self.genkeys.enableButtonsSignal.connect(self.enablebuttons)
        self.genkeys.disableButtonsSignal.connect(self.disablebuttons)

    def initunlock(self):
        self.unlock = UnlockMenu(self.ui, self, self.devhandler.da_handler, self.sendToLog)
        self.ui.unlockbutton.clicked.connect(lambda: self.unlock.unlock("unlock"))
        self.ui.lockbutton.clicked.connect(lambda: self.unlock.unlock("lock"))
        self.unlock.enableButtonsSignal.connect(self.enablebuttons)
        self.unlock.disableButtonsSignal.connect(self.disablebuttons)

    def initerase(self):
        self.eraseflash = EraseFlashWindow(self.ui, self, self.devhandler.da_handler, self.sendToLog)
        self.eraseflash.enableButtonsSignal.connect(self.enablebuttons)
        self.eraseflash.disableButtonsSignal.connect(self.disablebuttons)
        self.ui.eraseselectallpartitionscheckbox.clicked.connect(self.eraseflash.selectAll)
        self.ui.erasepartitionsbtn.clicked.connect(self.eraseflash.erasePartition)
        self.ui.eraserpmbbtn.clicked.connect(lambda: self.eraseflash.eraseFlash("rpmb"))
        self.ui.erasepreloaderbtn.clicked.connect(lambda: self.eraseflash.eraseFlash("boot1"))
        self.ui.eraseboot2btn.clicked.connect(lambda: self.eraseflash.eraseFlash("boot2"))

    def initwrite(self):
        self.writeflash = WriteFlashWindow(self.ui, self, self.devhandler.da_handler, self.sendToLog)
        self.writeflash.enableButtonsSignal.connect(self.enablebuttons)
        self.writeflash.disableButtonsSignal.connect(self.disablebuttons)
        self.ui.writeselectfromdir.clicked.connect(self.writeflash.selectFiles)
        self.ui.writeflashbtn.clicked.connect(lambda: self.writeflash.writeFlash("user"))
        self.ui.writepartbtn.clicked.connect(self.writeflash.writePartition)
        self.ui.writeboot2btn.clicked.connect(lambda: self.writeflash.writeFlash("boot2"))
        self.ui.writepreloaderbtn.clicked.connect(lambda: self.writeflash.writeFlash("boot1"))
        self.ui.writerpmbbtn.clicked.connect(lambda: self.writeflash.writeFlash("rpmb"))

    @Slot(str)
    def update_status_text(self, text):
        self.last_status_text = text
        self.ui.phoneDebugInfoTextbox.setText(text)

    @Slot()
    def disablebuttons(self):
        self.ui.readpreloaderbtn.setEnabled(False)
        self.ui.readpartitionsbtn.setEnabled(False)
        self.ui.readboot2btn.setEnabled(False)
        self.ui.readrpmbbtn.setEnabled(False)
        self.ui.readflashbtn.setEnabled(False)

        self.ui.writeflashbtn.setEnabled(False)
        self.ui.writepartbtn.setEnabled(False)
        self.ui.writepreloaderbtn.setEnabled(False)
        self.ui.writeboot2btn.setEnabled(False)
        self.ui.writerpmbbtn.setEnabled(False)

        self.ui.eraseboot2btn.setEnabled(False)
        self.ui.erasepreloaderbtn.setEnabled(False)
        self.ui.eraserpmbbtn.setEnabled(False)

        self.ui.generatekeybtn.setEnabled(False)
        self.ui.unlockbutton.setEnabled(False)
        self.ui.lockbutton.setEnabled(False)

    @Slot()
    def enablebuttons(self):
        self.ui.readpreloaderbtn.setEnabled(True)
        self.ui.readpartitionsbtn.setEnabled(True)
        self.ui.readboot2btn.setEnabled(True)
        self.ui.readrpmbbtn.setEnabled(True)
        self.ui.readflashbtn.setEnabled(True)

        self.ui.writeflashbtn.setEnabled(True)
        self.ui.writepartbtn.setEnabled(True)
        self.ui.writepreloaderbtn.setEnabled(True)
        self.ui.writeboot2btn.setEnabled(True)
        self.ui.writerpmbbtn.setEnabled(True)

        self.ui.eraseboot2btn.setEnabled(True)
        self.ui.erasepreloaderbtn.setEnabled(True)
        self.ui.eraserpmbbtn.setEnabled(True)

        self.ui.generatekeybtn.setEnabled(True)
        self.ui.unlockbutton.setEnabled(True)
        self.ui.lockbutton.setEnabled(True)
        self.ui.partProgress.setValue(100)
        self.ui.fullProgress.setValue(100)
        self.ui.fullProgressText.setText("")
        self.ui.partProgressText.setText(self.tr("Done."))
        self.Status = {}

    def getpartitions(self):
        data, guid_gpt = self.devhandler.da_handler.mtk.daloader.get_gpt()
        self.ui.readtitle.setText(QCoreApplication.translate("main",
                                                             "Error reading gpt" if guid_gpt is None
                                                             else "Select partitions to dump"))
        readpartition_list_widget_v_box = QVBoxLayout()
        readpartition_list_widget = QWidget(self)
        readpartition_list_widget.setLayout(readpartition_list_widget_v_box)
        self.ui.readpartitionList.setWidget(readpartition_list_widget)
        self.ui.readpartitionList.setWidgetResizable(True)
        # self.ui.readpartitionList.setGeometry(10,40,380,320)
        self.ui.readpartitionList.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.ui.readpartitionList.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.readpartitionCheckboxes = {}
        for partition in guid_gpt.partentries:
            self.readpartitionCheckboxes[partition.name] = {}
            self.readpartitionCheckboxes[partition.name]['size'] = (partition.sectors * guid_gpt.sectorsize)
            self.readpartitionCheckboxes[partition.name]['box'] = QCheckBox()
            self.readpartitionCheckboxes[partition.name]['box'].setText(
                partition.name + " (" + convert_size(partition.sectors * guid_gpt.sectorsize) + ")")
            readpartition_list_widget_v_box.addWidget(self.readpartitionCheckboxes[partition.name]['box'])

        writepartition_list_widget_v_box = QVBoxLayout()
        writepartition_list_widget = QWidget(self)
        writepartition_list_widget.setLayout(writepartition_list_widget_v_box)
        self.ui.writepartitionList.setWidget(writepartition_list_widget)
        self.ui.writepartitionList.setWidgetResizable(True)
        # self.ui.writepartitionList.setGeometry(10,40,380,320)
        self.ui.writepartitionList.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.ui.writepartitionList.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.writepartitionCheckboxes = {}
        for partition in guid_gpt.partentries:
            self.writepartitionCheckboxes[partition.name] = {}
            self.writepartitionCheckboxes[partition.name]['size'] = (partition.sectors * guid_gpt.sectorsize)
            vb = QVBoxLayout()
            qc = CheckBox()
            qc.setReadOnly(True)
            qc.setText(partition.name + " (" + convert_size(partition.sectors * guid_gpt.sectorsize) + ")")
            hc = QHBoxLayout()
            ll = QLineEdit()
            lb = QPushButton(QCoreApplication.translate("main", "Set"))
            lb.clicked.connect(partial(self.selectWriteFile, partition.name, qc, ll))
            hc.addWidget(ll)
            hc.addWidget(lb)
            vb.addWidget(qc)
            vb.addLayout(hc)
            ll.setDisabled(True)
            self.writepartitionCheckboxes[partition.name]['box'] = [qc, ll, lb]
            writepartition_list_widget_v_box.addLayout(vb)

        erasepartition_list_widget_v_box = QVBoxLayout()
        erasepartition_list_widget = QWidget(self)
        erasepartition_list_widget.setLayout(erasepartition_list_widget_v_box)
        self.ui.erasepartitionList.setWidget(erasepartition_list_widget)
        self.ui.erasepartitionList.setWidgetResizable(True)
        # self.ui.erasepartitionList.setGeometry(10,40,380,320)
        self.ui.erasepartitionList.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.ui.erasepartitionList.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.erasepartitionCheckboxes = {}
        for partition in guid_gpt.partentries:
            self.erasepartitionCheckboxes[partition.name] = {}
            self.erasepartitionCheckboxes[partition.name]['size'] = (partition.sectors * guid_gpt.sectorsize)
            self.erasepartitionCheckboxes[partition.name]['box'] = QCheckBox()
            self.erasepartitionCheckboxes[partition.name]['box'].setText(
                partition.name + " (" + convert_size(partition.sectors * guid_gpt.sectorsize) + ")")
            erasepartition_list_widget_v_box.addWidget(self.erasepartitionCheckboxes[partition.name]['box'])

    def selectWriteFile(self, partition, checkbox, lineedit):
        fname = self.fdialog.open(partition + ".bin")
        if fname is None:
            checkbox.setChecked(False)
            lineedit.setText("")
            lineedit.setDisabled(True)
            return ""
        checkbox.setChecked(True)
        lineedit.setText(fname)
        lineedit.setDisabled(False)
        return fname

    def sendToLog(self, info):
        self.ui.logBox.appendPlainText(time.strftime("[%H:%M:%S", time.localtime()) + "]: " + info)
        self.ui.logBox.verticalScrollBar().setValue(self.ui.logBox.verticalScrollBar().maximum())
        self.preconnectLogBox.appendPlainText(time.strftime("[%H:%M:%S", time.localtime()) + "]: " + info)
        self.preconnectLogBox.verticalScrollBar().setValue(self.preconnectLogBox.verticalScrollBar().maximum())

    def sendToProgress(self, progress):
        return

    @Slot()
    def updateGui(self, phone_info):
        with lock:
            self.phoneInfo = phone_info.copy()
            phone_info['chipset'] = phone_info['chipset'].replace("()", "")
            if phone_info['daInit']:
                self.ui.menuFile.setEnabled(True)
                self.setPreconnectDebugVisible(False)
                self.ui.bottomPanel.show()
                info_lines = [QCoreApplication.translate("main", "Device ready")]
                if phone_info['chipset']:
                    info_lines.append(phone_info['chipset'])
                if phone_info['bootMode']:
                    info_lines.append(phone_info['bootMode'])
                self.setConnectionState(
                    "connected",
                    "\n".join(info_lines),
                    QCoreApplication.translate("main", "DA initialized. Flash tools are ready below.")
                )
                self.ui.pic.setPixmap(self.device_connected_pixmap)
                self.spinnerAnim.stop()
                self.ui.spinner_pic.setHidden(True)
                self.ui.connectInfo.setHidden(True)
                self.ui.splitter.collapse_top()
                self.ui.partProgress.setHidden(False)
                self.ui.fullProgress.setHidden(False)
                if not self.device_initialized:
                    self.initread()
                    self.initkeys()
                    self.initunlock()
                    self.initerase()
                    self.initwrite()
                    self.getpartitions()
                    tw = self.ui.tabWidget
                    tw.tabBar().show()
                    for i in range(tw.count()):
                        tw.setTabVisible(i, True)
                    tw.setCurrentIndex(0)
                    tw.update()
                    tw.setHidden(False)
                    self.device_initialized = True
            else:
                self.ui.connectInfo.setHidden(False)
                if phone_info.get('cantConnect'):
                    self.setConnectionState(
                        "error",
                        QCoreApplication.translate("main", "Connection failed"),
                        QCoreApplication.translate(
                            "main",
                            "Initialization did not complete. Check the cable, drivers, or connection mode and try again."
                        )
                    )
                    self.ui.pic.setPixmap(self.device_error_pixmap)
                    self.spinnerAnim.stop()
                    self.ui.spinner_pic.setHidden(True)
                elif phone_info.get('cdcInit'):
                    info_lines = [QCoreApplication.translate("main", "Device detected")]
                    if phone_info['chipset']:
                        info_lines.append(phone_info['chipset'])
                    else:
                        info_lines.append(QCoreApplication.translate("main", "Reading model info..."))
                    if phone_info['bootMode']:
                        info_lines.append(phone_info['bootMode'])
                    self.setConnectionState(
                        "connecting",
                        "\n".join(info_lines),
                        self.last_status_text or QCoreApplication.translate(
                            "main", "Establishing handshake and configuring the download agent."
                        )
                    )
                    self.ui.pic.setPixmap(self.device_loading_pixmap)
                    self.spinnerAnim.start()
                    self.ui.spinner_pic.setHidden(False)
                else:
                    self.setConnectionState(
                        "waiting",
                        QCoreApplication.translate("main", "No phone detected."),
                        self.last_status_text or QCoreApplication.translate(
                            "main",
                            "Power off the phone, then connect it with the correct key combination for BootROM or Preloader mode."
                        )
                    )
                    self.ui.pic.setPixmap(self.device_not_found_pixmap)
                    self.spinnerAnim.start()
                    self.ui.spinner_pic.setHidden(False)

    def moveEvent(self, event):
        super().moveEvent(event)
        if self.preconnect_debug_visible and self.preconnectLogDialog.isVisible():
            self.positionPreconnectDebugDialog()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.preconnect_debug_visible and self.preconnectLogDialog.isVisible():
            self.positionPreconnectDebugDialog()

    def closeEvent(self, event):
        self.shutting_down = True
        if hasattr(self, "preconnectLogDialog"):
            self.preconnectLogDialog.blockSignals(True)
            self.preconnectLogDialog.hide()
        super().closeEvent(event)

    def spinnerAnimRot(self, angle):
        new_pixmap = self.spinner_base_pixmap.transformed(QTransform().rotate(angle), Qt.SmoothTransformation)
        xoffset = (new_pixmap.width() - self.spinner_base_pixmap.width()) // 2
        yoffset = (new_pixmap.height() - self.spinner_base_pixmap.height()) // 2
        rotated = new_pixmap.copy(
            xoffset,
            yoffset,
            self.spinner_base_pixmap.width(),
            self.spinner_base_pixmap.height()
        )
        self.ui.spinner_pic.setPixmap(rotated)

    def initpixmap(self):
        self.spinner_base_pixmap = QPixmap(path.get_images_path("phone_loading.png")).scaled(
            56, 56, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.spinner_base_pixmap.setDevicePixelRatio(2)
        self.ui.spinner_pic.setPixmap(self.spinner_base_pixmap)
        self.ui.spinner_pic.show()

        self.device_not_found_pixmap = QPixmap(path.get_images_path("phone_notfound.png"))
        self.device_loading_pixmap = QPixmap(path.get_images_path("phone_loading.png"))
        self.device_connected_pixmap = QPixmap(path.get_images_path("phone_connected.png"))
        self.device_error_pixmap = QPixmap(path.get_images_path("phone_error.png"))
        self.ui.pic.setPixmap(self.device_not_found_pixmap)

        logo = QPixmap(path.get_images_path("logo_256.png"))
        self.ui.logoPic.setPixmap(logo)

        self.spinnerAnim = QVariantAnimation()
        self.spinnerAnim.setDuration(3000)
        self.spinnerAnim.setStartValue(0)
        self.spinnerAnim.setEndValue(360)
        self.spinnerAnim.setLoopCount(-1)
        self.spinnerAnim.valueChanged.connect(self.spinnerAnimRot)

        self.ui.spinner_pic.setHidden(True)

    def toggle_dark_mode(self, checked: bool):
        self.app.setStyleSheet(DARK_THEME if checked else LIGHT_THEME)


def main():
    # Enable nice 4K Scaling
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"

    # Init the app window
    app = QApplication(sys.argv)

    # Detect system dark mode preference (Qt.ColorScheme available since Qt 6.5)
    is_dark = (app.styleHints().colorScheme() == Qt.ColorScheme.Dark)
    app.setStyleSheet(DARK_THEME if is_dark else LIGHT_THEME)

    load_translations(app)

    loglevel = logging.INFO
    devhandler = DeviceHandler(parent=app, preloader=None, loader=None, loglevel=loglevel)
    phoneInfo = {"chipset": "", "bootMode": "", "daInit": False, "cdcInit": False, "cantConnect": False}
    thread = asyncThread(parent=app, n=0, function=getDevInfo, parameters=[loglevel, phoneInfo, devhandler])
    win = MainWindow(thread=thread, app=app, devhandler=devhandler, phoneInfo=phoneInfo, loglevel=loglevel,
                     is_dark=is_dark)

    icon = QIcon()
    icon.addFile(path.get_images_path('logo_32.png'), QSize(32, 32))
    icon.addFile(path.get_images_path('logo_64.png'), QSize(64, 64))
    icon.addFile(path.get_images_path('logo_256.png'), QSize(256, 256))
    icon.addFile(path.get_images_path('logo_512.png'), QSize(512, 512))
    app.setWindowIcon(icon)
    win.setWindowIcon(icon)
    if sys.platform.startswith('win'):
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('MTKTools.Gui')
    dpiMultiplier = win.logicalDpiX()
    if dpiMultiplier == 72:
        dpiMultiplier = 2
    else:
        dpiMultiplier = 1
    win.setWindowTitle("MTKClient - Version 2.1.4")
    win.show()

    # Device setup
    devhandler.sendToLogSignal.connect(win.sendToLog)
    # Get the device info

    thread.sendToLogSignal.connect(win.sendToLog)
    thread.sendUpdateSignal.connect(win.updateGui)
    thread.sendToProgressSignal.connect(win.sendToProgress)
    thread.start()
    win.setdevhandler(devhandler)

    # Run loop the app
    try:
        app.exec()
    finally:
        # Prevent thread from not being closed and call error end codes
        if thread.isRunning():
            thread.quit()
            thread.wait(1000)
            if thread.isRunning():
                thread.terminate()
        thread.wait()


if __name__ == '__main__':
    main()

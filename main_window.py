"""
VaultKey — Main Window UI
Gold × matte black luxury vault aesthetic.
Master password screen, entry manager, password generator,
audit log, security dashboard — all with custom QPainter widgets.
"""

import os
import time
import hashlib
from pathlib import Path

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QTableWidget,
    QTableWidgetItem, QHeaderView, QTabWidget, QComboBox,
    QCheckBox, QSpinBox, QApplication, QSizePolicy,
    QProgressBar, QAbstractItemView, QMenu, QFileDialog,
    QMessageBox, QDialog, QDialogButtonBox, QFormLayout,
    QFrame, QListWidget, QListWidgetItem, QStackedWidget,
    QScrollArea, QGroupBox, QSlider
)
from PyQt5.QtCore import Qt, QTimer, QPoint, QSize, pyqtSignal
from PyQt5.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QLinearGradient,
    QRadialGradient, QCursor, QPainterPath, QIcon, QPixmap
)

from core.vault import (
    VaultDB, VaultEntry, VaultStats, ClipboardManager,
    VaultPasswordGen, CATEGORIES, CATEGORY_ICONS,
    CLIPBOARD_CLEAR, AUTO_LOCK
)


# ══════════════════════════════════════════════
#  PALETTE — Gold × void black luxury
# ══════════════════════════════════════════════
C = {
    "bg":      "#050400",
    "bg2":     "#0a0800",
    "bg3":     "#100c00",
    "panel":   "#080600",
    "border":  "#2a1f00",
    "border2": "#5a3f00",
    "gold":    "#ffd700",
    "gold2":   "#d4a017",
    "gold3":   "#8b6914",
    "gold_d":  "#1a1000",
    "amber":   "#ffb000",
    "copper":  "#b87333",
    "cream":   "#fff8dc",
    "green":   "#44ff88",
    "green_d": "#003311",
    "red":     "#ff4444",
    "red_d":   "#330000",
    "text":    "#c8a84b",
    "text2":   "#4a3800",
    "white":   "#fff8e8",
}

GLOBAL_STYLE = f"""
* {{
    font-family: 'Georgia', 'Palatino', serif;
    color: {C["text"]};
}}
QMainWindow, QWidget {{
    background: {C["bg"]};
}}
QTabWidget::pane {{
    border: 1px solid {C["border"]};
    background: {C["bg2"]};
}}
QTabBar::tab {{
    background: {C["bg3"]};
    color: {C["text2"]};
    padding: 9px 22px;
    border: 1px solid {C["border"]};
    border-bottom: none;
    font-size: 10px;
    letter-spacing: 2px;
    font-family: 'Courier New', monospace;
}}
QTabBar::tab:selected {{
    background: {C["panel"]};
    color: {C["gold"]};
    border-top: 2px solid {C["gold"]};
}}
QScrollBar:vertical {{
    background: {C["bg2"]}; width: 5px;
}}
QScrollBar::handle:vertical {{
    background: {C["border2"]}; border-radius: 2px; min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QLineEdit {{
    background: {C["bg3"]};
    border: 1px solid {C["border"]};
    border-radius: 4px;
    padding: 8px 12px;
    color: {C["cream"]};
    font-size: 12px;
    font-family: 'Courier New', monospace;
    selection-background-color: {C["gold_d"]};
}}
QLineEdit:focus {{ border-color: {C["gold"]}; }}
QComboBox {{
    background: {C["bg3"]};
    border: 1px solid {C["border"]};
    border-radius: 4px;
    padding: 6px 10px;
    color: {C["text"]};
    font-family: 'Courier New', monospace;
}}
QComboBox::drop-down {{ border: none; width: 20px; }}
QComboBox QAbstractItemView {{
    background: {C["bg3"]};
    border: 1px solid {C["gold"]};
    selection-background-color: {C["gold_d"]};
    color: {C["text"]};
}}
QTableWidget {{
    background: {C["bg2"]};
    gridline-color: {C["border"]};
    border: 1px solid {C["border"]};
    border-radius: 4px;
    alternate-background-color: {C["bg3"]};
    outline: 0;
    font-family: 'Courier New', monospace;
}}
QTableWidget::item {{ padding: 5px 8px; border: none; }}
QTableWidget::item:selected {{
    background: {C["gold_d"]};
    color: {C["gold"]};
}}
QHeaderView::section {{
    background: {C["bg3"]};
    color: {C["gold"]};
    padding: 7px 8px;
    border: none;
    border-bottom: 1px solid {C["border"]};
    font-size: 9px;
    letter-spacing: 2px;
    font-family: 'Courier New', monospace;
}}
QTextEdit {{
    background: {C["bg2"]};
    border: 1px solid {C["border"]};
    color: {C["text"]};
    font-size: 11px;
    font-family: 'Courier New', monospace;
}}
QProgressBar {{
    background: {C["bg3"]};
    border: 1px solid {C["border"]};
    border-radius: 3px;
    height: 6px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {C["gold3"]}, stop:1 {C["gold"]});
    border-radius: 3px;
}}
QCheckBox {{
    color: {C["text"]};
    font-size: 10px;
    spacing: 6px;
    font-family: 'Courier New', monospace;
}}
QCheckBox::indicator {{
    width: 13px; height: 13px;
    border: 1px solid {C["border2"]};
    border-radius: 2px;
    background: {C["bg3"]};
}}
QCheckBox::indicator:checked {{
    background: {C["gold3"]};
    border-color: {C["gold"]};
}}
QSlider::groove:horizontal {{
    background: {C["bg3"]};
    border: 1px solid {C["border"]};
    height: 4px;
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: {C["gold"]};
    width: 14px; height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}
QSlider::sub-page:horizontal {{
    background: {C["gold3"]};
    border-radius: 2px;
}}
QSpinBox {{
    background: {C["bg3"]};
    border: 1px solid {C["border"]};
    border-radius: 3px;
    padding: 5px;
    color: {C["text"]};
    font-family: 'Courier New', monospace;
}}
QGroupBox {{
    border: 1px solid {C["border"]};
    border-radius: 5px;
    margin-top: 14px;
    padding: 10px;
    font-size: 9px;
    letter-spacing: 2px;
    color: {C["text2"]};
    font-family: 'Courier New', monospace;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px; padding: 0 4px;
    color: {C["gold3"]};
}}
"""


# ══════════════════════════════════════════════
#  MASTER PASSWORD SCREEN
# ══════════════════════════════════════════════

class MasterPasswordScreen(QWidget):
    unlock_signal = pyqtSignal(str, bool)  # password, is_new_vault

    def __init__(self, vault_path: str):
        super().__init__()
        self._vault_path = vault_path
        self._is_new     = not os.path.exists(vault_path)
        self._attempts   = 0
        self._setup()

    def _setup(self):
        lo = QVBoxLayout(self)
        lo.setContentsMargins(0, 0, 0, 0)
        lo.setAlignment(Qt.AlignCenter)

        # Center card
        card = QWidget()
        card.setFixedSize(440, 480)
        card.setStyleSheet(f"""
            QWidget {{
                background: {C["bg2"]};
                border: 1px solid {C["border2"]};
                border-radius: 12px;
            }}
        """)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(40, 36, 40, 36)
        cl.setSpacing(16)

        # Lock icon (QPainter)
        lock_w = LockIconWidget()
        lock_w.setFixedHeight(80)
        cl.addWidget(lock_w)

        # Title
        title = QLabel("VAULTKEY")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {C["gold"]};
            letter-spacing: 8px;
            font-family: 'Courier New', monospace;
            background: transparent;
            border: none;
        """)
        sub = QLabel("SECURE PASSWORD VAULT" if not self._is_new else "CREATE YOUR VAULT")
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet(f"color: {C['text2']}; font-size: 9px; letter-spacing: 3px; "
                          f"font-family: 'Courier New', monospace; background: transparent; border: none;")

        cl.addWidget(title)
        cl.addWidget(sub)
        cl.addSpacing(8)

        # Password input
        self.pw_input = QLineEdit()
        self.pw_input.setEchoMode(QLineEdit.Password)
        self.pw_input.setFixedHeight(46)
        self.pw_input.setPlaceholderText(
            "Master password" if not self._is_new else "Create master password"
        )
        self.pw_input.returnPressed.connect(self._submit)
        cl.addWidget(self.pw_input)

        # Confirm (new vault only)
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setFixedHeight(46)
        self.confirm_input.setPlaceholderText("Confirm master password")
        self.confirm_input.returnPressed.connect(self._submit)
        self.confirm_input.setVisible(self._is_new)
        cl.addWidget(self.confirm_input)

        # Strength bar (new vault)
        self.strength_bar = QProgressBar()
        self.strength_bar.setFixedHeight(6)
        self.strength_bar.setTextVisible(False)
        self.strength_bar.setVisible(self._is_new)
        self.pw_input.textChanged.connect(self._update_strength)
        cl.addWidget(self.strength_bar)

        # Show password
        show_row = QHBoxLayout()
        self.show_cb = QCheckBox("Show password")
        self.show_cb.toggled.connect(
            lambda c: self.pw_input.setEchoMode(QLineEdit.Normal if c else QLineEdit.Password)
        )
        show_row.addWidget(self.show_cb)
        show_row.addStretch()
        cl.addLayout(show_row)

        # Message
        self.msg_label = QLabel("")
        self.msg_label.setAlignment(Qt.AlignCenter)
        self.msg_label.setStyleSheet(f"color: {C['red']}; font-size: 11px; "
                                     f"font-family: 'Courier New', monospace; background: transparent; border: none;")
        cl.addWidget(self.msg_label)

        # Button
        action = "CREATE VAULT" if self._is_new else "UNLOCK VAULT"
        self.btn = QPushButton(action)
        self.btn.setFixedHeight(46)
        self.btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C["gold3"]}, stop:1 {C["gold2"]});
                color: #000;
                font-size: 12px;
                font-weight: bold;
                letter-spacing: 3px;
                border-radius: 5px;
                border: none;
                font-family: 'Courier New', monospace;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C["gold2"]}, stop:1 {C["gold"]});
            }}
        """)
        self.btn.clicked.connect(self._submit)
        cl.addWidget(self.btn)

        lo.addWidget(card, alignment=Qt.AlignCenter)

    def _update_strength(self, text: str):
        score = VaultPasswordGen.strength(text)
        self.strength_bar.setValue(score)
        if score < 30:
            clr = C["red"]
        elif score < 60:
            clr = C["amber"]
        else:
            clr = C["green"]
        self.strength_bar.setStyleSheet(f"""
            QProgressBar {{ background: {C["bg3"]}; border: 1px solid {C["border"]}; border-radius: 2px; height: 6px; }}
            QProgressBar::chunk {{ background: {clr}; border-radius: 2px; }}
        """)

    def _submit(self):
        pw = self.pw_input.text()
        if not pw:
            self.msg_label.setText("Enter your master password")
            return
        if self._is_new:
            if len(pw) < 8:
                self.msg_label.setText("Master password must be at least 8 characters")
                return
            if pw != self.confirm_input.text():
                self.msg_label.setText("Passwords do not match")
                return
        self._attempts += 1
        self.unlock_signal.emit(pw, self._is_new)

    def show_error(self, msg: str):
        self.msg_label.setText(msg)
        self.pw_input.clear()
        self.pw_input.setFocus()


# ══════════════════════════════════════════════
#  MAIN VAULT WINDOW
# ══════════════════════════════════════════════

class VaultKeyWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._vault_path  = str(Path.home() / ".vaultkey" / "vault.db")
        self._db          = None
        self._entries     = []
        self._filtered    = []
        self._clipboard   = ClipboardManager()
        self._lock_timer  = QTimer()
        self._lock_timer.timeout.connect(self._check_auto_lock)
        self._lock_timer.start(10000)
        self._clip_timer  = QTimer()
        self._clip_countdown = 0

        os.makedirs(os.path.dirname(self._vault_path), exist_ok=True)

        self._setup_window()
        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)
        self.setStyleSheet(GLOBAL_STYLE)

        self._show_master_screen()

    def _setup_window(self):
        self.setWindowTitle("VAULTKEY  ///  SECURE PASSWORD VAULT")
        screen = QApplication.primaryScreen().geometry()
        w = int(screen.width()  * 0.86)
        h = int(screen.height() * 0.86)
        self.resize(w, h)
        self.move((screen.width() - w) // 2, (screen.height() - h) // 2)

    # ─── MASTER SCREEN ────────────────────────
    def _show_master_screen(self):
        self._master_screen = MasterPasswordScreen(self._vault_path)
        self._master_screen.unlock_signal.connect(self._on_master_submit)
        self._master_screen.setStyleSheet(f"background: {C['bg']};")
        self._stack.addWidget(self._master_screen)
        self._stack.setCurrentWidget(self._master_screen)

    def _on_master_submit(self, password: str, is_new: bool):
        self._db = VaultDB(self._vault_path)
        if is_new:
            ok = self._db.create(password)
            if not ok:
                self._master_screen.show_error("Failed to create vault")
                return
        else:
            ok, msg = self._db.open(password)
            if not ok:
                self._master_screen.show_error(f"⚠ {msg}")
                return

        self._clipboard.set_app(QApplication.instance())
        self._build_vault_ui()

    # ─── VAULT UI ─────────────────────────────
    def _build_vault_ui(self):
        vault_widget = QWidget()
        vault_widget.setStyleSheet(f"background: {C['bg']};")
        vl = QVBoxLayout(vault_widget)
        vl.setContentsMargins(0, 0, 0, 0)
        vl.setSpacing(0)

        vl.addWidget(self._build_topbar())

        tabs = QTabWidget()
        tabs.setDocumentMode(True)
        tabs.addTab(self._build_vault_tab(),    "  ◈  VAULT  ")
        tabs.addTab(self._build_generator_tab(),"  ⬡  GENERATOR  ")
        tabs.addTab(self._build_security_tab(), "  ☰  SECURITY  ")
        tabs.addTab(self._build_audit_tab(),    "  ≡  AUDIT LOG  ")
        tabs.addTab(self._build_settings_tab(), "  ⚙  SETTINGS  ")
        vl.addWidget(tabs)
        vl.addWidget(self._build_statusbar())

        self._stack.addWidget(vault_widget)
        self._stack.setCurrentWidget(vault_widget)
        self._refresh_entries()

    # ── TOP BAR ───────────────────────────────
    def _build_topbar(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(58)
        bar.setStyleSheet(f"""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #030200, stop:0.5 #0f0a00, stop:1 #030200);
            border-bottom: 2px solid {C["border2"]};
        """)
        lo = QHBoxLayout(bar)
        lo.setContentsMargins(24, 0, 24, 0)

        icon = QLabel("🔐")
        icon.setStyleSheet("font-size: 24px; margin-right: 4px;")
        t1 = QLabel("VAULT")
        t1.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {C['gold']}; "
                         f"letter-spacing: 5px; font-family: 'Courier New', monospace;")
        t2 = QLabel("KEY")
        t2.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {C['amber']}; "
                         f"letter-spacing: 5px; font-family: 'Courier New', monospace;")
        sub = QLabel("   ///   SECURE PASSWORD VAULT")
        sub.setStyleSheet(f"font-size: 9px; color: {C['text2']}; letter-spacing: 3px; "
                          f"margin-top: 8px; font-family: 'Courier New', monospace;")

        lo.addWidget(icon)
        lo.addWidget(t1)
        lo.addWidget(t2)
        lo.addWidget(sub)
        lo.addStretch()

        # Stats
        self.hdr_count = self._hdr_stat("ENTRIES",  "0",  C["gold"])
        self.hdr_weak  = self._hdr_stat("WEAK",     "0",  C["red"])
        self.hdr_reuse = self._hdr_stat("REUSED",   "0",  C["amber"])

        btn_lock = self._btn("🔒 LOCK", C["gold2"], self._lock_vault)
        btn_lock.setFixedHeight(34)

        for w in [self.hdr_count, self.hdr_weak, self.hdr_reuse]:
            lo.addWidget(w)
        lo.addSpacing(12)
        lo.addWidget(btn_lock)
        return bar

    def _hdr_stat(self, label, val, color) -> QWidget:
        w  = QWidget()
        w.setStyleSheet(f"background: {C['bg3']}; border: 1px solid {C['border']}; border-radius: 3px;")
        vl = QVBoxLayout(w)
        vl.setContentsMargins(12, 4, 12, 4)
        vl.setSpacing(1)
        lb = QLabel(label)
        lb.setStyleSheet(f"font-size: 8px; letter-spacing: 2px; color: {C['text2']}; "
                         f"background: transparent; border: none; font-family: 'Courier New', monospace;")
        vl2 = QLabel(val)
        vl2.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {color}; "
                          f"background: transparent; border: none; font-family: 'Courier New', monospace;")
        vl2.setObjectName("val")
        vl.addWidget(lb)
        vl.addWidget(vl2)
        return w

    def _upd(self, card, txt):
        w = card.findChild(QLabel, "val")
        if w:
            w.setText(txt)

    # ── VAULT TAB ─────────────────────────────
    def _build_vault_tab(self) -> QWidget:
        tab = QWidget()
        lo  = QHBoxLayout(tab)
        lo.setContentsMargins(12, 12, 12, 12)
        lo.setSpacing(10)

        # Left sidebar — search + category filter
        sidebar = QWidget()
        sidebar.setFixedWidth(220)
        sl = QVBoxLayout(sidebar)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search vault…")
        self.search_input.textChanged.connect(self._apply_filter)

        cat_label = QLabel("CATEGORY")
        cat_label.setStyleSheet(f"color: {C['text2']}; font-size: 9px; letter-spacing: 2px; "
                                f"font-family: 'Courier New', monospace;")
        self.cat_list = QListWidget()
        self.cat_list.setStyleSheet(f"""
            QListWidget {{
                background: {C["bg2"]};
                border: 1px solid {C["border"]};
                border-radius: 4px;
                outline: 0;
                font-family: 'Courier New', monospace;
            }}
            QListWidget::item {{
                padding: 6px 10px;
                color: {C["text"]};
            }}
            QListWidget::item:selected {{
                background: {C["gold_d"]};
                color: {C["gold"]};
            }}
        """)
        self.cat_list.addItem("⬡  All Entries")
        self.cat_list.addItem("★  Favourites")
        self.cat_list.addItem("⚠  Weak Passwords")
        self.cat_list.addSeparator()
        for cat in CATEGORIES:
            icon = CATEGORY_ICONS.get(cat, "◈")
            self.cat_list.addItem(f"{icon}  {cat}")
        self.cat_list.setCurrentRow(0)
        self.cat_list.currentRowChanged.connect(self._apply_filter)

        btn_add = self._btn("+ ADD ENTRY", C["gold"], self._open_add_dialog)
        btn_add.setFixedHeight(38)

        sl.addWidget(self.search_input)
        sl.addWidget(cat_label)
        sl.addWidget(self.cat_list)
        sl.addStretch()
        sl.addWidget(btn_add)

        # Right — entry table
        right = QWidget()
        rl    = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)

        self.entry_table = self._make_table(
            ["", "TITLE", "USERNAME", "URL", "CATEGORY", "STRENGTH", "UPDATED"]
        )
        self.entry_table.setColumnWidth(0, 32)
        self.entry_table.doubleClicked.connect(self._on_entry_double_click)
        self.entry_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.entry_table.customContextMenuRequested.connect(self._entry_ctx_menu)

        rl.addWidget(self.entry_table)

        # Clipboard countdown
        self.clip_bar = QProgressBar()
        self.clip_bar.setFixedHeight(4)
        self.clip_bar.setTextVisible(False)
        self.clip_bar.setVisible(False)
        self.clip_label = QLabel("")
        self.clip_label.setStyleSheet(f"color: {C['text2']}; font-size: 9px; "
                                      f"font-family: 'Courier New', monospace;")
        cb_row = QHBoxLayout()
        cb_row.addWidget(self.clip_label)
        cb_row.addWidget(self.clip_bar)
        rl.addLayout(cb_row)
        rl.addWidget(self.clip_bar)

        lo.addWidget(self._panel("CATEGORIES", sidebar))
        lo.addWidget(self._panel("ENTRIES", right))
        return tab

    # ── GENERATOR TAB ─────────────────────────
    def _build_generator_tab(self) -> QWidget:
        tab = QWidget()
        lo  = QVBoxLayout(tab)
        lo.setContentsMargins(40, 30, 40, 30)
        lo.setSpacing(16)

        title = QLabel("PASSWORD GENERATOR")
        title.setStyleSheet(f"font-size: 16px; color: {C['gold']}; letter-spacing: 4px; "
                            f"font-family: 'Courier New', monospace;")
        lo.addWidget(title)

        # Options
        opt_row = QHBoxLayout()
        self.g_upper  = QCheckBox("UPPERCASE");   self.g_upper.setChecked(True)
        self.g_lower  = QCheckBox("LOWERCASE");   self.g_lower.setChecked(True)
        self.g_digits = QCheckBox("DIGITS");      self.g_digits.setChecked(True)
        self.g_sym    = QCheckBox("SYMBOLS");     self.g_sym.setChecked(True)
        self.g_noamb  = QCheckBox("NO AMBIGUOUS")
        for cb in [self.g_upper, self.g_lower, self.g_digits, self.g_sym, self.g_noamb]:
            opt_row.addWidget(cb)
            cb.toggled.connect(self._preview_password)
        opt_row.addStretch()

        # Length slider
        len_row = QHBoxLayout()
        len_row.addWidget(QLabel("LENGTH:"))
        self.g_len_slider = QSlider(Qt.Horizontal)
        self.g_len_slider.setRange(8, 64)
        self.g_len_slider.setValue(16)
        self.g_len_slider.valueChanged.connect(self._on_g_len)
        self.g_len_label = QLabel("16")
        self.g_len_label.setStyleSheet(f"color: {C['gold']}; font-size: 14px; min-width: 28px; "
                                       f"font-family: 'Courier New', monospace;")
        len_row.addWidget(self.g_len_slider)
        len_row.addWidget(self.g_len_label)

        # Password display
        self.gen_pw_display = QLineEdit()
        self.gen_pw_display.setReadOnly(True)
        self.gen_pw_display.setFixedHeight(52)
        self.gen_pw_display.setStyleSheet(f"""
            QLineEdit {{
                background: {C["bg3"]};
                border: 2px solid {C["border2"]};
                border-radius: 6px;
                padding: 10px 16px;
                color: {C["gold"]};
                font-size: 16px;
                font-family: 'Courier New', monospace;
                font-weight: bold;
                letter-spacing: 2px;
            }}
        """)

        # Strength bar
        self.gen_strength_bar = QProgressBar()
        self.gen_strength_bar.setFixedHeight(8)
        self.gen_strength_bar.setTextVisible(False)

        # Buttons
        btn_row = QHBoxLayout()
        btn_gen    = self._btn("⬡ GENERATE",    C["gold"],   self._generate_password)
        btn_gen.setFixedHeight(42)
        btn_phrase = self._btn("◈ PASSPHRASE",  C["amber"],  self._generate_passphrase)
        btn_phrase.setFixedHeight(42)
        btn_copy   = self._btn("⎘ COPY",        C["text"],   self._copy_generated)
        btn_copy.setFixedHeight(42)
        btn_use    = self._btn("✓ USE IN ENTRY", C["green"],  self._use_generated)
        btn_use.setFixedHeight(42)
        for b in [btn_gen, btn_phrase, btn_copy, btn_use]:
            btn_row.addWidget(b)

        lo.addLayout(opt_row)
        lo.addLayout(len_row)
        lo.addWidget(self.gen_pw_display)
        lo.addWidget(self.gen_strength_bar)
        lo.addLayout(btn_row)
        lo.addStretch()
        self._preview_password()
        return tab

    # ── SECURITY TAB ──────────────────────────
    def _build_security_tab(self) -> QWidget:
        tab = QWidget()
        lo  = QGridLayout(tab)
        lo.setContentsMargins(12, 12, 12, 12)
        lo.setSpacing(10)

        self.sec_gauge  = SecurityGaugeWidget()
        lo.addWidget(self._panel("VAULT HEALTH", self.sec_gauge), 0, 0)

        self.sec_cats   = CatBreakdownWidget()
        lo.addWidget(self._panel("CATEGORIES", self.sec_cats), 0, 1)

        self.sec_issues = SecurityIssuesWidget()
        lo.addWidget(self._panel("SECURITY ISSUES", self.sec_issues), 1, 0, 1, 2)

        lo.setColumnStretch(0, 1)
        lo.setColumnStretch(1, 1)
        lo.setRowStretch(0, 2)
        lo.setRowStretch(1, 3)
        return tab

    # ── AUDIT LOG TAB ─────────────────────────
    def _build_audit_tab(self) -> QWidget:
        tab = QWidget()
        lo  = QVBoxLayout(tab)
        lo.setContentsMargins(12, 12, 12, 12)

        self.audit_table = self._make_table(["TIME", "ACTION", "ENTRY ID", "DETAILS"])
        lo.addWidget(self.audit_table)
        return tab

    # ── SETTINGS TAB ──────────────────────────
    def _build_settings_tab(self) -> QWidget:
        tab = QWidget()
        lo  = QVBoxLayout(tab)
        lo.setContentsMargins(30, 24, 30, 24)
        lo.setSpacing(16)

        # Change master password
        chg_grp = QGroupBox("CHANGE MASTER PASSWORD")
        cgl = QVBoxLayout(chg_grp)
        self.set_old_pw  = QLineEdit(); self.set_old_pw.setEchoMode(QLineEdit.Password)
        self.set_old_pw.setPlaceholderText("Current master password")
        self.set_new_pw  = QLineEdit(); self.set_new_pw.setEchoMode(QLineEdit.Password)
        self.set_new_pw.setPlaceholderText("New master password")
        self.set_new_pw2 = QLineEdit(); self.set_new_pw2.setEchoMode(QLineEdit.Password)
        self.set_new_pw2.setPlaceholderText("Confirm new master password")
        btn_chg = self._btn("⬡ CHANGE PASSWORD", C["gold"], self._change_master)
        for w in [self.set_old_pw, self.set_new_pw, self.set_new_pw2, btn_chg]:
            cgl.addWidget(w)

        # Auto-lock
        lock_row = QHBoxLayout()
        lock_row.addWidget(QLabel("AUTO-LOCK AFTER (minutes):"))
        self.set_lock_time = QSpinBox()
        self.set_lock_time.setRange(1, 60)
        self.set_lock_time.setValue(AUTO_LOCK // 60)
        self.set_lock_time.setMaximumWidth(80)
        lock_row.addWidget(self.set_lock_time)
        lock_row.addStretch()

        # Clipboard
        clip_row = QHBoxLayout()
        clip_row.addWidget(QLabel("CLIPBOARD CLEAR AFTER (seconds):"))
        self.set_clip_time = QSpinBox()
        self.set_clip_time.setRange(5, 120)
        self.set_clip_time.setValue(CLIPBOARD_CLEAR)
        self.set_clip_time.setMaximumWidth(80)
        clip_row.addWidget(self.set_clip_time)
        clip_row.addStretch()

        # Export
        exp_grp = QGroupBox("EXPORT")
        egl = QHBoxLayout(exp_grp)
        btn_exp_json = self._btn("↓ EXPORT JSON (no passwords)", C["text2"],
                                 lambda: self._export(False))
        btn_exp_full = self._btn("↓ EXPORT FULL (with passwords)", C["amber"],
                                 lambda: self._export(True))
        egl.addWidget(btn_exp_json)
        egl.addWidget(btn_exp_full)
        egl.addStretch()

        lo.addWidget(chg_grp)
        lo.addLayout(lock_row)
        lo.addLayout(clip_row)
        lo.addWidget(exp_grp)
        lo.addStretch()
        return tab

    # ── STATUS BAR ────────────────────────────
    def _build_statusbar(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(22)
        bar.setStyleSheet(f"background: {C['bg3']}; border-top: 1px solid {C['border']};")
        lo = QHBoxLayout(bar)
        lo.setContentsMargins(14, 0, 14, 0)
        self.sb_left  = QLabel("VAULTKEY  ///  UNLOCKED")
        self.sb_left.setStyleSheet(f"color: {C['text2']}; font-size: 9px; letter-spacing: 2px; "
                                   f"font-family: 'Courier New', monospace;")
        self.sb_right = QLabel("")
        self.sb_right.setStyleSheet(f"color: {C['text2']}; font-size: 9px; "
                                    f"font-family: 'Courier New', monospace;")
        lo.addWidget(self.sb_left)
        lo.addStretch()
        lo.addWidget(self.sb_right)
        return bar

    # ─── HELPERS ──────────────────────────────
    def _panel(self, title, inner) -> QWidget:
        outer = QWidget()
        outer.setStyleSheet(f"""
            QWidget {{
                background: {C['panel']};
                border: 1px solid {C['border']};
                border-radius: 5px;
            }}
        """)
        vl = QVBoxLayout(outer)
        vl.setContentsMargins(0, 0, 0, 0)
        vl.setSpacing(0)
        hdr = QWidget()
        hdr.setFixedHeight(28)
        hdr.setStyleSheet(f"""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {C["bg3"]}, stop:1 {C["bg2"]});
            border-bottom: 1px solid {C["border"]};
            border-radius: 5px 5px 0 0;
        """)
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(12, 0, 12, 0)
        lbl = QLabel(title)
        lbl.setStyleSheet(f"font-size: 9px; letter-spacing: 3px; color: {C['gold3']}; "
                          f"background: transparent; border: none; font-family: 'Courier New', monospace;")
        hl.addWidget(lbl)
        wrap = QWidget()
        wrap.setStyleSheet("background: transparent; border: none;")
        wl = QVBoxLayout(wrap)
        wl.setContentsMargins(6, 6, 6, 6)
        wl.addWidget(inner)
        vl.addWidget(hdr)
        vl.addWidget(wrap)
        return outer

    def _make_table(self, headers) -> QTableWidget:
        t = QTableWidget(0, len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.setEditTriggers(QTableWidget.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.setAlternatingRowColors(True)
        h = t.horizontalHeader()
        h.setStretchLastSection(True)
        h.setSectionResizeMode(QHeaderView.ResizeToContents)
        t.verticalHeader().setVisible(False)
        return t

    def _btn(self, text, color, slot) -> QPushButton:
        b = QPushButton(text)
        b.setCursor(QCursor(Qt.PointingHandCursor))
        b.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: 1px solid {color};
                color: {color};
                font-size: 10px;
                letter-spacing: 2px;
                border-radius: 4px;
                padding: 4px 14px;
                font-family: 'Courier New', monospace;
            }}
            QPushButton:hover {{ background: {color}22; }}
            QPushButton:pressed {{ background: {color}44; }}
            QPushButton:disabled {{ border-color: {C['border']}; color: {C['text2']}; }}
        """)
        b.clicked.connect(slot)
        return b

    # ─── ENTRY LOGIC ──────────────────────────
    def _refresh_entries(self):
        if not self._db or not self._db.is_unlocked():
            return
        self._entries = self._db.get_all_entries()
        self._apply_filter()
        self._refresh_stats()
        self._refresh_security()
        self._refresh_audit()

    def _apply_filter(self):
        query   = self.search_input.text().lower() if hasattr(self, "search_input") else ""
        row_idx = self.cat_list.currentRow() if hasattr(self, "cat_list") else 0

        filtered = self._entries[:]

        if row_idx == 1:   # Favourites
            filtered = [e for e in filtered if e.favourite]
        elif row_idx == 2: # Weak
            filtered = [e for e in filtered if e.strength < 40]
        elif row_idx >= 4: # Category
            cat_name = CATEGORIES[row_idx - 4] if row_idx - 4 < len(CATEGORIES) else ""
            filtered = [e for e in filtered if e.category == cat_name]

        if query:
            filtered = [e for e in filtered if e.matches(query)]

        self._filtered = filtered
        self._populate_entry_table(filtered)

    def _populate_entry_table(self, entries):
        t = self.entry_table
        t.setRowCount(0)
        for e in entries:
            row = t.rowCount()
            t.insertRow(row)

            # Favourite star
            fav_item = QTableWidgetItem("★" if e.favourite else "")
            fav_item.setForeground(QColor(C["gold"]))
            fav_item.setTextAlignment(Qt.AlignCenter)
            t.setItem(row, 0, fav_item)

            strength_clr = (C["red"] if e.strength < 40 else
                           C["amber"] if e.strength < 70 else C["green"])

            vals = [
                e.title, e.username,
                e.url[:40] if e.url else "—",
                e.category,
                f"{e.strength}/100",
                time.strftime("%Y-%m-%d", time.localtime(e.updated_at)),
            ]
            for col, val in enumerate(vals, 1):
                item = QTableWidgetItem(val)
                if col == 5:
                    item.setForeground(QColor(strength_clr))
                else:
                    item.setForeground(QColor(C["text"]))
                t.setItem(row, col, item)

            # Store entry_id in row
            t.item(row, 1).setData(Qt.UserRole, e.entry_id)

    def _get_selected_entry(self) -> int:
        row  = self.entry_table.currentRow()
        item = self.entry_table.item(row, 1)
        if item:
            return item.data(Qt.UserRole)
        return -1

    def _on_entry_double_click(self, idx):
        entry_id = self._get_selected_entry()
        if entry_id > 0:
            self._open_entry_dialog(entry_id)

    def _entry_ctx_menu(self, pos: QPoint):
        entry_id = self._get_selected_entry()
        if entry_id < 0:
            return
        entry = next((e for e in self._entries if e.entry_id == entry_id), None)
        if not entry:
            return

        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{ background: {C['bg3']}; border: 1px solid {C['border']}; }}
            QMenu::item {{ padding: 7px 22px; color: {C['text']}; font-family: 'Courier New', monospace; }}
            QMenu::item:selected {{ background: {C['gold_d']}; color: {C['gold']}; }}
        """)
        menu.addAction("⎘ Copy Password").triggered.connect(
            lambda: self._copy_to_clip(entry.password, "Password"))
        menu.addAction("⎘ Copy Username").triggered.connect(
            lambda: self._copy_to_clip(entry.username, "Username"))
        menu.addAction("✏ Edit Entry").triggered.connect(
            lambda: self._open_entry_dialog(entry_id))
        menu.addAction("★ Toggle Favourite").triggered.connect(
            lambda: self._toggle_favourite(entry_id))
        menu.addSeparator()
        menu.addAction("✕ Delete Entry").triggered.connect(
            lambda: self._delete_entry(entry_id))
        menu.exec_(self.entry_table.viewport().mapToGlobal(pos))

    def _copy_to_clip(self, text: str, label: str):
        timeout = self._clipboard.copy(text)
        self.sb_left.setText(f"⎘ {label} copied — clears in {timeout}s")
        self.clip_label.setText(f"Clipboard clears in {timeout}s")
        self.clip_bar.setMaximum(timeout)
        self.clip_bar.setValue(timeout)
        self.clip_bar.setVisible(True)
        self._clip_countdown = timeout
        self._clip_timer = QTimer()
        self._clip_timer.timeout.connect(self._tick_clip)
        self._clip_timer.start(1000)

    def _tick_clip(self):
        self._clip_countdown -= 1
        self.clip_bar.setValue(self._clip_countdown)
        self.clip_label.setText(f"Clipboard clears in {self._clip_countdown}s")
        if self._clip_countdown <= 0:
            self._clip_timer.stop()
            self.clip_bar.setVisible(False)
            self.clip_label.setText("")
            self.sb_left.setText("Clipboard cleared")

    def _open_add_dialog(self):
        dlg = EntryDialog(self, None)
        if dlg.exec_() == QDialog.Accepted:
            entry = dlg.get_entry()
            entry.strength = VaultPasswordGen.strength(entry.password)
            self._db.add_entry(entry)
            self._refresh_entries()
            self.sb_left.setText(f"Entry added: {entry.title}")

    def _open_entry_dialog(self, entry_id: int):
        entry = self._db.get_entry(entry_id)
        if not entry:
            return
        dlg = EntryDialog(self, entry)
        if dlg.exec_() == QDialog.Accepted:
            updated = dlg.get_entry()
            updated.entry_id = entry_id
            updated.strength = VaultPasswordGen.strength(updated.password)
            self._db.update_entry(updated)
            self._refresh_entries()
            self.sb_left.setText(f"Entry updated: {updated.title}")

    def _delete_entry(self, entry_id: int):
        entry = next((e for e in self._entries if e.entry_id == entry_id), None)
        title = entry.title if entry else str(entry_id)
        reply = QMessageBox.question(
            self, "Delete Entry",
            f"Delete '{title}'? This cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._db.delete_entry(entry_id)
            self._refresh_entries()
            self.sb_left.setText(f"Deleted: {title}")

    def _toggle_favourite(self, entry_id: int):
        entry = self._db.get_entry(entry_id)
        if entry:
            entry.favourite = not entry.favourite
            self._db.update_entry(entry)
            self._refresh_entries()

    # ─── GENERATOR LOGIC ──────────────────────
    def _on_g_len(self, v: int):
        self.g_len_label.setText(str(v))
        self._preview_password()

    def _preview_password(self):
        pw = VaultPasswordGen.generate(
            length=self.g_len_slider.value() if hasattr(self, "g_len_slider") else 16,
            upper=self.g_upper.isChecked() if hasattr(self, "g_upper") else True,
            lower=self.g_lower.isChecked() if hasattr(self, "g_lower") else True,
            digits=self.g_digits.isChecked() if hasattr(self, "g_digits") else True,
            symbols=self.g_sym.isChecked() if hasattr(self, "g_sym") else True,
            exclude_ambiguous=self.g_noamb.isChecked() if hasattr(self, "g_noamb") else False,
        )
        if hasattr(self, "gen_pw_display"):
            self.gen_pw_display.setText(pw)
            score = VaultPasswordGen.strength(pw)
            self.gen_strength_bar.setValue(score)

    def _generate_password(self):
        self._preview_password()

    def _generate_passphrase(self):
        pw = VaultPasswordGen.passphrase(4)
        self.gen_pw_display.setText(pw)
        self.gen_strength_bar.setValue(VaultPasswordGen.strength(pw))

    def _copy_generated(self):
        pw = self.gen_pw_display.text()
        if pw:
            self._copy_to_clip(pw, "Generated password")

    def _use_generated(self):
        pw = self.gen_pw_display.text()
        if pw:
            dlg = EntryDialog(self, None, prefill_password=pw)
            if dlg.exec_() == QDialog.Accepted:
                entry = dlg.get_entry()
                entry.strength = VaultPasswordGen.strength(entry.password)
                self._db.add_entry(entry)
                self._refresh_entries()

    # ─── STATS / SECURITY ─────────────────────
    def _refresh_stats(self):
        stats = self._db.get_stats()
        self._upd(self.hdr_count, str(stats.total_entries))
        self._upd(self.hdr_weak,  str(stats.weak_passwords))
        self._upd(self.hdr_reuse, str(stats.reused_passwords))

    def _refresh_security(self):
        stats = self._db.get_stats()
        if hasattr(self, "sec_gauge"):
            self.sec_gauge.set_stats(stats)
        if hasattr(self, "sec_cats"):
            self.sec_cats.set_data(stats.categories)
        if hasattr(self, "sec_issues"):
            self.sec_issues.set_stats(stats)

    def _refresh_audit(self):
        if not hasattr(self, "audit_table"):
            return
        log = self._db.get_audit_log(100)
        self.audit_table.setRowCount(0)
        for entry in log:
            row = self.audit_table.rowCount()
            self.audit_table.insertRow(row)
            ts  = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(entry["timestamp"]))
            clr = {
                "ADD":    C["green"],
                "UPDATE": C["amber"],
                "DELETE": C["red"],
                "UNLOCK": C["gold"],
                "LOCK":   C["text2"],
            }.get(entry["action"], C["text"])
            for col, val in enumerate([ts, entry["action"],
                                       str(entry["entry_id"] or "—"),
                                       entry["details"] or ""]):
                item = QTableWidgetItem(val)
                item.setForeground(QColor(clr if col == 1 else C["text"]))
                self.audit_table.setItem(row, col, item)

    # ─── SETTINGS ACTIONS ─────────────────────
    def _change_master(self):
        old = self.set_old_pw.text()
        new = self.set_new_pw.text()
        c2  = self.set_new_pw2.text()
        if new != c2:
            QMessageBox.warning(self, "VaultKey", "New passwords do not match")
            return
        if len(new) < 8:
            QMessageBox.warning(self, "VaultKey", "New password must be at least 8 characters")
            return
        ok, msg = self._db.change_master_password(old, new)
        if ok:
            QMessageBox.information(self, "VaultKey", msg)
            for w in [self.set_old_pw, self.set_new_pw, self.set_new_pw2]:
                w.clear()
        else:
            QMessageBox.critical(self, "VaultKey", msg)

    def _export(self, include_passwords: bool):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Vault", "", "JSON (*.json)"
        )
        if not path:
            return
        try:
            data = self._db.export_json(include_passwords)
            with open(path, "w") as f:
                f.write(data)
            self.sb_left.setText(f"Exported → {path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))

    # ─── VAULT LOCK ───────────────────────────
    def _lock_vault(self):
        if self._db:
            self._db.lock()
        self._clipboard.cancel()
        QApplication.clipboard().setText("")
        self._stack.setCurrentIndex(0)
        self.sb_left.setText("VAULT LOCKED")

    def _check_auto_lock(self):
        if self._db and self._db.is_unlocked() and self._db.is_timed_out():
            self._lock_vault()

    def closeEvent(self, event):
        if self._db:
            self._clipboard.cancel()
            QApplication.clipboard().setText("")
            self._db.close()
        event.accept()


# ══════════════════════════════════════════════
#  ENTRY DIALOG
# ══════════════════════════════════════════════

class EntryDialog(QDialog):
    def __init__(self, parent, entry: VaultEntry = None, prefill_password: str = ""):
        super().__init__(parent)
        self._entry = entry
        self.setWindowTitle("Edit Entry" if entry else "Add Entry")
        self.setFixedWidth(480)
        self.setStyleSheet(GLOBAL_STYLE + f"""
            QDialog {{
                background: {C["bg2"]};
                border: 1px solid {C["border2"]};
            }}
        """)
        self._build()
        if entry:
            self._populate(entry)
        if prefill_password:
            self.pw_edit.setText(prefill_password)

    def _build(self):
        lo = QVBoxLayout(self)
        lo.setContentsMargins(24, 20, 24, 20)
        lo.setSpacing(12)

        fl = QFormLayout()
        fl.setLabelAlignment(Qt.AlignRight)
        fl.setVerticalSpacing(10)

        def _lbl(text):
            l = QLabel(text)
            l.setStyleSheet(f"color: {C['text2']}; font-size: 10px; letter-spacing: 1px; "
                            f"font-family: 'Courier New', monospace;")
            return l

        self.title_edit    = QLineEdit(); self.title_edit.setPlaceholderText("My Account")
        self.username_edit = QLineEdit(); self.username_edit.setPlaceholderText("user@example.com")

        pw_row = QHBoxLayout()
        self.pw_edit = QLineEdit(); self.pw_edit.setEchoMode(QLineEdit.Password)
        self.pw_edit.setPlaceholderText("Password")
        self.pw_edit.textChanged.connect(self._update_pw_strength)
        btn_gen = QPushButton("⬡")
        btn_gen.setFixedWidth(32)
        btn_gen.setStyleSheet(f"background: transparent; border: 1px solid {C['border']}; "
                              f"color: {C['gold']}; border-radius: 3px;")
        btn_gen.clicked.connect(self._auto_gen)
        btn_show = QCheckBox("show")
        btn_show.toggled.connect(
            lambda c: self.pw_edit.setEchoMode(QLineEdit.Normal if c else QLineEdit.Password)
        )
        pw_row.addWidget(self.pw_edit)
        pw_row.addWidget(btn_gen)
        pw_row.addWidget(btn_show)

        self.pw_strength = QProgressBar()
        self.pw_strength.setFixedHeight(5)
        self.pw_strength.setTextVisible(False)

        self.url_edit    = QLineEdit(); self.url_edit.setPlaceholderText("https://example.com")
        self.cat_combo   = QComboBox()
        for cat in CATEGORIES:
            self.cat_combo.addItem(f"{CATEGORY_ICONS.get(cat, '◈')} {cat}", cat)

        self.tags_edit  = QLineEdit(); self.tags_edit.setPlaceholderText("work, personal, finance")
        self.notes_edit = QTextEdit(); self.notes_edit.setMaximumHeight(80)
        self.fav_cb     = QCheckBox("Mark as favourite ★")

        pw_widget = QWidget()
        pw_widget.setStyleSheet("background: transparent;")
        pwl = QVBoxLayout(pw_widget)
        pwl.setContentsMargins(0, 0, 0, 0)
        pwl.setSpacing(3)
        pwl.addLayout(pw_row)
        pwl.addWidget(self.pw_strength)

        fl.addRow(_lbl("TITLE:"),    self.title_edit)
        fl.addRow(_lbl("USERNAME:"), self.username_edit)
        fl.addRow(_lbl("PASSWORD:"), pw_widget)
        fl.addRow(_lbl("URL:"),      self.url_edit)
        fl.addRow(_lbl("CATEGORY:"), self.cat_combo)
        fl.addRow(_lbl("TAGS:"),     self.tags_edit)
        fl.addRow(_lbl("NOTES:"),    self.notes_edit)
        fl.addRow("",                self.fav_cb)

        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        bb.button(QDialogButtonBox.Ok).setStyleSheet(f"""
            QPushButton {{
                background: {C["gold3"]};
                color: #000;
                border: none;
                border-radius: 4px;
                padding: 6px 20px;
                font-family: 'Courier New', monospace;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: {C["gold2"]}; }}
        """)
        lo.addLayout(fl)
        lo.addWidget(bb)

    def _update_pw_strength(self, text: str):
        score = VaultPasswordGen.strength(text)
        self.pw_strength.setValue(score)
        clr = C["red"] if score < 40 else C["amber"] if score < 70 else C["green"]
        self.pw_strength.setStyleSheet(f"""
            QProgressBar {{ background: {C["bg3"]}; border: none; border-radius: 2px; height: 5px; }}
            QProgressBar::chunk {{ background: {clr}; border-radius: 2px; }}
        """)

    def _auto_gen(self):
        pw = VaultPasswordGen.generate(16)
        self.pw_edit.setText(pw)

    def _populate(self, e: VaultEntry):
        self.title_edit.setText(e.title)
        self.username_edit.setText(e.username)
        self.pw_edit.setText(e.password)
        self.url_edit.setText(e.url)
        idx = CATEGORIES.index(e.category) if e.category in CATEGORIES else 0
        self.cat_combo.setCurrentIndex(idx)
        self.tags_edit.setText(", ".join(e.tags))
        self.notes_edit.setPlainText(e.notes)
        self.fav_cb.setChecked(e.favourite)
        self._update_pw_strength(e.password)

    def get_entry(self) -> VaultEntry:
        tags = [t.strip() for t in self.tags_edit.text().split(",") if t.strip()]
        return VaultEntry(
            title=self.title_edit.text(),
            username=self.username_edit.text(),
            password=self.pw_edit.text(),
            url=self.url_edit.text(),
            category=self.cat_combo.currentData() or "Other",
            tags=tags,
            notes=self.notes_edit.toPlainText(),
            favourite=self.fav_cb.isChecked(),
        )


# ══════════════════════════════════════════════
#  CUSTOM WIDGETS
# ══════════════════════════════════════════════

class LockIconWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._angle = 0
        t = QTimer(self)
        t.timeout.connect(self._tick)
        t.start(40)

    def _tick(self):
        self._angle = (self._angle + 1) % 360
        self.update()

    def paintEvent(self, _):
        import math
        p    = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w // 2, h // 2

        # Outer glow ring
        for i in range(3):
            alpha = 40 - i * 12
            r     = 28 + i * 4
            p.setPen(QPen(QColor(255, 215, 0, alpha), 2))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(cx - r, cy - r, r * 2, r * 2)

        # Lock body
        p.setPen(QPen(QColor(C["gold"]), 2))
        p.setBrush(QColor(C["gold_d"]))
        p.drawRoundedRect(cx - 16, cy - 6, 32, 24, 4, 4)

        # Lock shackle
        p.setPen(QPen(QColor(C["gold"]), 3))
        p.setBrush(Qt.NoBrush)
        p.drawArc(cx - 10, cy - 20, 20, 20, 0, 180 * 16)

        # Keyhole
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(C["gold"]))
        p.drawEllipse(cx - 4, cy + 2, 8, 8)
        p.drawRect(cx - 2, cy + 8, 4, 6)


class SecurityGaugeWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._stats = None
        self.setMinimumHeight(160)
        QTimer(self).timeout_connect = None
        t = QTimer(self)
        t.timeout.connect(self.update)
        t.start(100)

    def set_stats(self, stats: VaultStats):
        self._stats = stats
        self.update()

    def paintEvent(self, _):
        p    = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w // 2, h // 2
        r = min(w, h) // 2 - 14

        s = self._stats
        if not s or s.total_entries == 0:
            p.setPen(QColor(C["text2"]))
            p.setFont(QFont("Courier New", 10))
            p.drawText(cx - 50, cy, "No entries yet")
            return

        # Health score
        health = 100
        if s.total_entries > 0:
            health -= int((s.weak_passwords / s.total_entries) * 40)
            health -= int((s.reused_passwords / s.total_entries) * 30)
            health -= int((s.old_passwords / s.total_entries) * 20)
        health = max(0, health)

        clr = QColor(C["green"] if health >= 70 else C["amber"] if health >= 40 else C["red"])

        # Track
        p.setPen(QPen(QColor(C["border2"]), 8))
        p.drawEllipse(cx - r, cy - r, r * 2, r * 2)

        # Arc
        span = int((health / 100) * 270)
        pen  = QPen(clr, 10)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.drawArc(cx - r + 4, cy - r + 4, (r-4)*2, (r-4)*2, 135*16, -span*16)

        # Center text
        p.setPen(clr)
        p.setFont(QFont("Courier New", 18, QFont.Bold))
        p.drawText(cx - 20, cy + 6, f"{health}")
        p.setPen(QColor(C["text2"]))
        p.setFont(QFont("Courier New", 8))
        p.drawText(cx - 24, cy + 20, "HEALTH")


class CatBreakdownWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._data = {}
        self.setMinimumHeight(120)

    def set_data(self, data: dict):
        self._data = data
        self.update()

    def paintEvent(self, _):
        if not self._data:
            return
        p      = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h   = self.width(), self.height()
        total  = max(sum(self._data.values()), 1)
        items  = sorted(self._data.items(), key=lambda x: x[1], reverse=True)[:8]
        barH   = 16
        gap    = 5

        for i, (cat, count) in enumerate(items):
            y    = 8 + i * (barH + gap)
            frac = count / total
            bw   = int((w - 110) * frac)

            p.fillRect(100, y, w - 110, barH, QColor(C["bg3"]))
            if bw > 0:
                grad = QLinearGradient(100, 0, 100 + bw, 0)
                grad.setColorAt(0, QColor(C["gold3"]))
                grad.setColorAt(1, QColor(C["gold"]))
                p.fillRect(100, y, bw, barH, QBrush(grad))

            p.setPen(QColor(C["text"]))
            p.setFont(QFont("Courier New", 8))
            icon = CATEGORY_ICONS.get(cat, "◈")
            p.drawText(4, y + barH - 2, f"{icon} {cat[:10]}")
            p.setPen(QColor(C["gold"]))
            p.drawText(w - 24, y + barH - 2, str(count))


class SecurityIssuesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._stats = None
        self.setMinimumHeight(100)

    def set_stats(self, stats: VaultStats):
        self._stats = stats
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = self._stats
        if not s:
            return

        issues = []
        if s.weak_passwords > 0:
            issues.append((C["red"],   f"⚠ {s.weak_passwords} weak password(s) — weakest: '{s.weakest}'"))
        if s.reused_passwords > 0:
            issues.append((C["amber"], f"⚠ {s.reused_passwords} reused password(s)"))
        if s.old_passwords > 0:
            issues.append((C["amber"], f"⚠ {s.old_passwords} password(s) older than 90 days"))
        if s.no_url > 0:
            issues.append((C["text2"], f"ℹ {s.no_url} entries without URL"))
        if not issues:
            issues.append((C["green"], "✔ No security issues found — vault is healthy!"))

        y = 18
        for clr, msg in issues:
            p.setPen(QColor(clr))
            p.setFont(QFont("Courier New", 10))
            p.drawText(8, y, msg)
            y += 24

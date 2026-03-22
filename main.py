"""
╔══════════════════════════════════════════════════════╗
║  🔐 VAULTKEY — Secure Password Vault v1.0           ║
║  AES-256-GCM · PBKDF2 · Auto-lock · Clipboard wipe  ║
╚══════════════════════════════════════════════════════╝
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for pkg in ("core", "ui"):
    p = os.path.join(os.path.dirname(__file__), pkg, "__init__.py")
    if not os.path.exists(p):
        open(p, "w").close()

os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
from PyQt5.QtWidgets import QApplication
from ui.main_window import VaultKeyWindow

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = VaultKeyWindow()
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()

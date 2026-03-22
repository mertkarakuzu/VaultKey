# 🔐 VAULTKEY — Secure Password Vault v1.0

> AES-256-GCM encrypted local password manager.  
> Gold × matte black luxury aesthetic · PyQt5 · No cloud, no telemetry  
> Cross-platform: Windows / macOS / Linux

---

## ✦ Security Architecture

| Layer | Implementation |
|---|---|
| Encryption | AES-256-GCM (authenticated encryption) |
| Key Derivation | PBKDF2-HMAC-SHA256, 600,000 iterations |
| Salt | 32 bytes cryptographically random |
| Master Password | Never stored — only a PBKDF2 verifier |
| Storage | Encrypted SQLite `.db` at `~/.vaultkey/vault.db` |
| Clipboard | Auto-wipe after 30 seconds (configurable) |
| Auto-lock | Inactivity timeout (default 5 minutes) |
| Audit Log | Every action timestamped in SQLite |

---

## ✦ Features

**Vault Manager**
- Add, edit, delete, favourite entries
- 12 categories with icons
- Tags for flexible organisation
- Search across title, username, URL, category, tags
- Sidebar category filter
- Double-click or right-click context menu

**Password Generator (integrated)**
- Uppercase, lowercase, digits, symbols — configurable
- Length slider 8–64
- Exclude ambiguous characters option
- Passphrase mode (word-based)
- One-click "Use in Entry"

**Security Dashboard**
- Vault health score (0-100)
- Weak password detection (score < 40)
- Reused password detection (SHA-256 hash comparison)
- Old password detection (> 90 days)
- Category breakdown chart
- Specific issue list with entry names

**Audit Log**
- Full history: UNLOCK, LOCK, ADD, UPDATE, DELETE, CHANGE_MASTER
- Timestamped and entry-linked

**Settings**
- Change master password (re-encrypts all entries)
- Configurable auto-lock timeout
- Configurable clipboard clear timeout
- JSON export (with or without passwords)

---

## ✦ Installation

```bash
# Recommended — full AES-256-GCM
pip install PyQt5 cryptography

# Minimal — works with stdlib fallback (less secure)
pip install PyQt5

python main.py
```

First run: create a new vault with a strong master password.  
Vault stored at: `~/.vaultkey/vault.db`

---

## ✦ Legal Notice

VaultKey stores data locally with no cloud sync. Your master password is never stored or transmitted. Back up your vault file regularly.

---

*VaultKey v1.0 · PyQt5 + cryptography · MIT License*

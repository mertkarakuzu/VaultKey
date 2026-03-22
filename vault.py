"""
VaultKey — Core Vault Engine
AES-256-GCM encryption, PBKDF2 key derivation,
encrypted SQLite vault, entry & category management.
"""

import os
import json
import time
import hmac
import hashlib
import secrets
import sqlite3
import base64
import struct
import threading
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List, Dict, Tuple
from pathlib import Path

# ── Optional cryptography import ─────────────────────────────
try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.backends import default_backend
    HAS_CRYPTOGRAPHY = True
except ImportError:
    HAS_CRYPTOGRAPHY = False


# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────

VAULT_VERSION     = 2
SALT_SIZE         = 32
NONCE_SIZE        = 12
KEY_SIZE          = 32      # AES-256
PBKDF2_ITERATIONS = 600_000
PBKDF2_HASH       = "sha256"
CLIPBOARD_CLEAR   = 30      # seconds
AUTO_LOCK         = 300     # seconds of inactivity

CATEGORIES = [
    "Login", "Email", "Banking", "Social Media",
    "Shopping", "Work", "Development", "Crypto",
    "Notes", "Identity", "Network", "Other",
]

CATEGORY_ICONS = {
    "Login":        "🔑",
    "Email":        "📧",
    "Banking":      "🏦",
    "Social Media": "📱",
    "Shopping":     "🛒",
    "Work":         "💼",
    "Development":  "💻",
    "Crypto":       "₿",
    "Notes":        "📝",
    "Identity":     "🪪",
    "Network":      "🌐",
    "Other":        "📦",
}

# Password strength wordlist (for generator)
WORDLIST = [
    "falcon", "river", "storm", "blade", "frost", "tiger", "quantum",
    "delta", "viper", "forge", "ghost", "cipher", "nexus", "omega",
    "solar", "zenith", "cosmic", "vector", "prism", "cobalt", "neon",
    "raven", "phoenix", "dragon", "serpent", "wolf", "lynx", "hawk",
    "thunder", "lightning", "inferno", "shadow", "oracle", "titan",
    "cascade", "tempest", "vortex", "fortress", "sentinel", "guardian",
]


# ─────────────────────────────────────────────
#  DATA CLASSES
# ─────────────────────────────────────────────

@dataclass
class VaultEntry:
    entry_id:    int         = 0
    title:       str         = ""
    username:    str         = ""
    password:    str         = ""
    url:         str         = ""
    category:    str         = "Other"
    tags:        List[str]   = field(default_factory=list)
    notes:       str         = ""
    created_at:  float       = field(default_factory=time.time)
    updated_at:  float       = field(default_factory=time.time)
    accessed_at: float       = field(default_factory=time.time)
    favourite:   bool        = False
    strength:    int         = 0   # 0-100

    def to_dict(self) -> dict:
        return {
            "id":          self.entry_id,
            "title":       self.title,
            "username":    self.username,
            "password":    "●" * len(self.password),
            "url":         self.url,
            "category":    self.category,
            "tags":        self.tags,
            "notes":       self.notes[:50],
            "created_at":  self.created_at,
            "updated_at":  self.updated_at,
            "favourite":   self.favourite,
            "strength":    self.strength,
        }

    def matches(self, query: str) -> bool:
        q = query.lower()
        return (q in self.title.lower() or
                q in self.username.lower() or
                q in self.url.lower() or
                q in self.category.lower() or
                any(q in t.lower() for t in self.tags))


@dataclass
class VaultStats:
    total_entries:   int   = 0
    weak_passwords:  int   = 0
    reused_passwords: int  = 0
    old_passwords:   int   = 0
    no_url:          int   = 0
    categories:      Dict[str, int] = field(default_factory=dict)
    avg_strength:    float = 0.0
    strongest:       str   = ""
    weakest:         str   = ""


# ─────────────────────────────────────────────
#  CRYPTO ENGINE
# ─────────────────────────────────────────────

class CryptoEngine:
    """AES-256-GCM with PBKDF2 key derivation"""

    @staticmethod
    def derive_key(password: str, salt: bytes) -> bytes:
        if HAS_CRYPTOGRAPHY:
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=KEY_SIZE,
                salt=salt,
                iterations=PBKDF2_ITERATIONS,
                backend=default_backend(),
            )
            return kdf.derive(password.encode("utf-8"))
        else:
            # stdlib fallback
            return hashlib.pbkdf2_hmac(
                PBKDF2_HASH,
                password.encode("utf-8"),
                salt,
                PBKDF2_ITERATIONS,
                dklen=KEY_SIZE,
            )

    @staticmethod
    def encrypt(data: bytes, key: bytes) -> bytes:
        """Returns nonce + ciphertext + tag (GCM)"""
        nonce = secrets.token_bytes(NONCE_SIZE)
        if HAS_CRYPTOGRAPHY:
            aesgcm     = AESGCM(key)
            ciphertext = aesgcm.encrypt(nonce, data, None)
            return nonce + ciphertext
        else:
            # Fallback: XOR stream cipher (NOT production-grade, for demo only)
            import itertools
            keystream = hashlib.sha256(key + nonce).digest() * (len(data) // 32 + 1)
            ct = bytes(a ^ b for a, b in zip(data, keystream[:len(data)]))
            # Simple HMAC tag
            tag = hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]
            return nonce + ct + tag

    @staticmethod
    def decrypt(blob: bytes, key: bytes) -> bytes:
        """Decrypts nonce + ciphertext (+ GCM tag)"""
        nonce      = blob[:NONCE_SIZE]
        ciphertext = blob[NONCE_SIZE:]
        if HAS_CRYPTOGRAPHY:
            aesgcm = AESGCM(key)
            return aesgcm.decrypt(nonce, ciphertext, None)
        else:
            ct  = ciphertext[:-16]
            tag = ciphertext[-16:]
            expected = hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]
            if not hmac.compare_digest(tag, expected):
                raise ValueError("MAC verification failed")
            import itertools
            keystream = hashlib.sha256(key + nonce).digest() * (len(ct) // 32 + 1)
            return bytes(a ^ b for a, b in zip(ct, keystream[:len(ct)]))

    @staticmethod
    def hash_master(password: str, salt: bytes) -> bytes:
        """Store a verifier hash (never the key itself)"""
        verifier_salt = salt + b"verifier"
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode(), verifier_salt, 100_000, dklen=32
        )


# ─────────────────────────────────────────────
#  VAULT DATABASE
# ─────────────────────────────────────────────

class VaultDB:
    """Encrypted SQLite vault"""

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS vault_meta (
        key   TEXT PRIMARY KEY,
        value TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS entries (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        encrypted    BLOB    NOT NULL,
        category     TEXT    NOT NULL DEFAULT 'Other',
        favourite    INTEGER NOT NULL DEFAULT 0,
        strength     INTEGER NOT NULL DEFAULT 0,
        created_at   REAL    NOT NULL,
        updated_at   REAL    NOT NULL,
        accessed_at  REAL    NOT NULL
    );
    CREATE TABLE IF NOT EXISTS audit_log (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        action     TEXT NOT NULL,
        entry_id   INTEGER,
        timestamp  REAL NOT NULL,
        details    TEXT
    );
    """

    def __init__(self, vault_path: str):
        self._path   = vault_path
        self._conn   = None
        self._key    = None
        self._lock   = threading.RLock()
        self._last_activity = time.time()

    # ── Open / Create ──────────────────────────
    def create(self, master_password: str) -> bool:
        try:
            salt     = secrets.token_bytes(SALT_SIZE)
            key      = CryptoEngine.derive_key(master_password, salt)
            verifier = CryptoEngine.hash_master(master_password, salt)

            conn = sqlite3.connect(self._path)
            conn.executescript(self.SCHEMA)
            conn.execute("INSERT OR REPLACE INTO vault_meta VALUES (?, ?)",
                         ("salt",     base64.b64encode(salt).decode()))
            conn.execute("INSERT OR REPLACE INTO vault_meta VALUES (?, ?)",
                         ("verifier", base64.b64encode(verifier).decode()))
            conn.execute("INSERT OR REPLACE INTO vault_meta VALUES (?, ?)",
                         ("version",  str(VAULT_VERSION)))
            conn.execute("INSERT OR REPLACE INTO vault_meta VALUES (?, ?)",
                         ("created",  str(time.time())))
            conn.commit()
            conn.close()

            self._conn = sqlite3.connect(self._path)
            self._key  = key
            return True
        except Exception as e:
            return False

    def open(self, master_password: str) -> Tuple[bool, str]:
        if not os.path.exists(self._path):
            return False, "Vault file not found"
        try:
            conn = sqlite3.connect(self._path)
            row  = conn.execute(
                "SELECT value FROM vault_meta WHERE key='salt'"
            ).fetchone()
            if not row:
                return False, "Invalid vault file"

            salt     = base64.b64decode(row[0])
            verifier_row = conn.execute(
                "SELECT value FROM vault_meta WHERE key='verifier'"
            ).fetchone()
            if not verifier_row:
                return False, "Invalid vault file (no verifier)"

            stored_verifier = base64.b64decode(verifier_row[0])
            test_verifier   = CryptoEngine.hash_master(master_password, salt)

            if not hmac.compare_digest(stored_verifier, test_verifier):
                conn.close()
                return False, "Wrong master password"

            key = CryptoEngine.derive_key(master_password, salt)
            conn.close()

            self._conn = sqlite3.connect(self._path)
            self._key  = key
            self._last_activity = time.time()
            self._audit("UNLOCK", None, "Vault unlocked")
            return True, "OK"
        except Exception as e:
            return False, str(e)

    def lock(self):
        with self._lock:
            self._audit("LOCK", None, "Vault locked")
            self._key = None

    def is_unlocked(self) -> bool:
        return self._key is not None

    def is_timed_out(self) -> bool:
        return time.time() - self._last_activity > AUTO_LOCK

    def touch(self):
        self._last_activity = time.time()

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None
        self._key = None

    # ── CRUD ──────────────────────────────────
    def add_entry(self, entry: VaultEntry) -> int:
        if not self.is_unlocked():
            raise PermissionError("Vault is locked")
        with self._lock:
            self.touch()
            data  = json.dumps({
                "title":    entry.title,
                "username": entry.username,
                "password": entry.password,
                "url":      entry.url,
                "tags":     entry.tags,
                "notes":    entry.notes,
            }).encode()
            blob = CryptoEngine.encrypt(data, self._key)
            cur  = self._conn.execute(
                """INSERT INTO entries
                   (encrypted, category, favourite, strength, created_at, updated_at, accessed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (blob, entry.category, int(entry.favourite),
                 entry.strength, entry.created_at, entry.updated_at, entry.accessed_at)
            )
            self._conn.commit()
            entry_id = cur.lastrowid
            self._audit("ADD", entry_id, f"Added: {entry.title}")
            return entry_id

    def update_entry(self, entry: VaultEntry) -> bool:
        if not self.is_unlocked():
            raise PermissionError("Vault is locked")
        with self._lock:
            self.touch()
            entry.updated_at = time.time()
            data  = json.dumps({
                "title":    entry.title,
                "username": entry.username,
                "password": entry.password,
                "url":      entry.url,
                "tags":     entry.tags,
                "notes":    entry.notes,
            }).encode()
            blob = CryptoEngine.encrypt(data, self._key)
            self._conn.execute(
                """UPDATE entries SET encrypted=?, category=?, favourite=?,
                   strength=?, updated_at=? WHERE id=?""",
                (blob, entry.category, int(entry.favourite),
                 entry.strength, entry.updated_at, entry.entry_id)
            )
            self._conn.commit()
            self._audit("UPDATE", entry.entry_id, f"Updated: {entry.title}")
            return True

    def delete_entry(self, entry_id: int) -> bool:
        if not self.is_unlocked():
            raise PermissionError("Vault is locked")
        with self._lock:
            self.touch()
            self._conn.execute("DELETE FROM entries WHERE id=?", (entry_id,))
            self._conn.commit()
            self._audit("DELETE", entry_id, "Entry deleted")
            return True

    def get_all_entries(self) -> List[VaultEntry]:
        if not self.is_unlocked():
            return []
        with self._lock:
            self.touch()
            rows = self._conn.execute(
                "SELECT id, encrypted, category, favourite, strength, "
                "created_at, updated_at, accessed_at FROM entries ORDER BY updated_at DESC"
            ).fetchall()
            entries = []
            for row in rows:
                try:
                    data  = CryptoEngine.decrypt(row[1], self._key)
                    plain = json.loads(data.decode())
                    e = VaultEntry(
                        entry_id=row[0],
                        title=plain.get("title", ""),
                        username=plain.get("username", ""),
                        password=plain.get("password", ""),
                        url=plain.get("url", ""),
                        category=row[2],
                        favourite=bool(row[3]),
                        strength=row[4],
                        tags=plain.get("tags", []),
                        notes=plain.get("notes", ""),
                        created_at=row[5],
                        updated_at=row[6],
                        accessed_at=row[7],
                    )
                    entries.append(e)
                except Exception:
                    pass
            return entries

    def get_entry(self, entry_id: int) -> Optional[VaultEntry]:
        entries = self.get_all_entries()
        for e in entries:
            if e.entry_id == entry_id:
                e.accessed_at = time.time()
                self._conn.execute(
                    "UPDATE entries SET accessed_at=? WHERE id=?",
                    (e.accessed_at, entry_id)
                )
                self._conn.commit()
                return e
        return None

    def get_stats(self) -> VaultStats:
        entries = self.get_all_entries()
        stats   = VaultStats(total_entries=len(entries))
        if not entries:
            return stats

        pw_set  = {}
        total_s = 0
        ninety_days = time.time() - 90 * 86400

        for e in entries:
            stats.categories[e.category] = stats.categories.get(e.category, 0) + 1
            if e.strength < 40:
                stats.weak_passwords += 1
            if not e.url:
                stats.no_url += 1
            if e.updated_at < ninety_days:
                stats.old_passwords += 1
            total_s += e.strength
            if e.password:
                ph = hashlib.sha256(e.password.encode()).hexdigest()
                pw_set[ph] = pw_set.get(ph, 0) + 1

        stats.reused_passwords = sum(1 for v in pw_set.values() if v > 1)
        stats.avg_strength     = total_s / len(entries) if entries else 0

        sorted_e = sorted(entries, key=lambda x: x.strength)
        if sorted_e:
            stats.weakest   = sorted_e[0].title
            stats.strongest = sorted_e[-1].title
        return stats

    def get_audit_log(self, limit: int = 50) -> List[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT action, entry_id, timestamp, details FROM audit_log "
                "ORDER BY timestamp DESC LIMIT ?", (limit,)
            ).fetchall()
            return [{"action": r[0], "entry_id": r[1],
                     "timestamp": r[2], "details": r[3]} for r in rows]

    def change_master_password(self, old_pw: str, new_pw: str) -> Tuple[bool, str]:
        ok, msg = self.open(old_pw) if not self.is_unlocked() else (True, "OK")
        if not ok:
            return False, msg
        with self._lock:
            entries = self.get_all_entries()
            new_salt = secrets.token_bytes(SALT_SIZE)
            new_key  = CryptoEngine.derive_key(new_pw, new_salt)
            new_ver  = CryptoEngine.hash_master(new_pw, new_salt)

            self._conn.execute("UPDATE vault_meta SET value=? WHERE key='salt'",
                               (base64.b64encode(new_salt).decode(),))
            self._conn.execute("UPDATE vault_meta SET value=? WHERE key='verifier'",
                               (base64.b64encode(new_ver).decode(),))

            # Re-encrypt all entries with new key
            old_key = self._key
            self._key = new_key
            for e in entries:
                self.update_entry(e)

            self._conn.commit()
            self._audit("CHANGE_MASTER", None, "Master password changed")
            return True, "Master password changed successfully"

    def _audit(self, action: str, entry_id: Optional[int], details: str):
        try:
            self._conn.execute(
                "INSERT INTO audit_log (action, entry_id, timestamp, details) VALUES (?,?,?,?)",
                (action, entry_id, time.time(), details)
            )
            self._conn.commit()
        except Exception:
            pass

    def export_json(self, include_passwords: bool = False) -> str:
        entries = self.get_all_entries()
        data = []
        for e in entries:
            d = e.to_dict()
            if include_passwords:
                d["password"] = e.password
            data.append(d)
        return json.dumps(data, indent=2, ensure_ascii=False)


# ─────────────────────────────────────────────
#  CLIPBOARD MANAGER
# ─────────────────────────────────────────────

class ClipboardManager:
    """Auto-clears clipboard after timeout"""

    def __init__(self, timeout: int = CLIPBOARD_CLEAR):
        self.timeout  = timeout
        self._timer   = None
        self._app     = None

    def set_app(self, app):
        self._app = app

    def copy(self, text: str, label: str = ""):
        if self._app:
            self._app.clipboard().setText(text)
        if self._timer:
            self._timer.cancel()
        self._timer = threading.Timer(self.timeout, self._clear)
        self._timer.daemon = True
        self._timer.start()
        return self.timeout

    def _clear(self):
        if self._app:
            self._app.clipboard().setText("")

    def cancel(self):
        if self._timer:
            self._timer.cancel()


# ─────────────────────────────────────────────
#  PASSWORD GENERATOR (integrated)
# ─────────────────────────────────────────────

class VaultPasswordGen:
    @staticmethod
    def generate(length: int = 16,
                 upper: bool = True, lower: bool = True,
                 digits: bool = True, symbols: bool = True,
                 exclude_ambiguous: bool = False) -> str:
        import string as _str
        ambiguous = "Il1O0B8"
        pool = ""
        if upper:
            c = _str.ascii_uppercase
            pool += "".join(ch for ch in c if not exclude_ambiguous or ch not in ambiguous)
        if lower:
            c = _str.ascii_lowercase
            pool += "".join(ch for ch in c if not exclude_ambiguous or ch not in ambiguous)
        if digits:
            c = _str.digits
            pool += "".join(ch for ch in c if not exclude_ambiguous or ch not in ambiguous)
        if symbols:
            pool += "!@#$%^&*()-_=+[]{}|;:,.<>?"
        if not pool:
            pool = _str.ascii_letters + _str.digits

        guaranteed = []
        if upper:
            guaranteed.append(secrets.choice(
                "".join(c for c in _str.ascii_uppercase
                        if not exclude_ambiguous or c not in ambiguous)))
        if lower:
            guaranteed.append(secrets.choice(
                "".join(c for c in _str.ascii_lowercase
                        if not exclude_ambiguous or c not in ambiguous)))
        if digits:
            guaranteed.append(secrets.choice(
                "".join(c for c in _str.digits
                        if not exclude_ambiguous or c not in ambiguous)))
        if symbols:
            guaranteed.append(secrets.choice("!@#$%^&*()-_=+[]{}|;:,.<>?"))

        rest = [secrets.choice(pool) for _ in range(max(0, length - len(guaranteed)))]
        combined = guaranteed + rest
        for i in range(len(combined) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            combined[i], combined[j] = combined[j], combined[i]
        return "".join(combined)

    @staticmethod
    def passphrase(n_words: int = 4) -> str:
        words = [secrets.choice(WORDLIST).capitalize() for _ in range(n_words)]
        return "-".join(words) + str(secrets.randbelow(100))

    @staticmethod
    def strength(password: str) -> int:
        import math as _m
        if not password:
            return 0
        cs = 0
        if any(c.isupper() for c in password):   cs += 26
        if any(c.islower() for c in password):   cs += 26
        if any(c.isdigit() for c in password):   cs += 10
        if any(not c.isalnum() for c in password): cs += 32
        entropy = len(password) * _m.log2(max(cs, 1))
        score = min(int(entropy / 128 * 100), 100)
        common = {"password","123456","admin","letmein","qwerty","abc123"}
        if password.lower() in common:
            score = min(score, 5)
        return score

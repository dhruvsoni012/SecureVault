 
# database.py
import os
import sqlite3
from cryptography.fernet import Fernet
from auth import get_kek
import base64
from datetime import datetime

DB_PATH = "data/vault.db"
VAULT_KEY_FILE = "data/vault.key"


def init_db():
    if not os.path.exists("data"):
        os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS passwords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL,
            username TEXT NOT NULL,
            email TEXT,
            mobile TEXT,
            password BLOB NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def load_or_create_vault_key(master_password: str) -> bytes:
    """Return the decrypted Fernet key used for the vault."""
    if not os.path.exists(VAULT_KEY_FILE):
        raw_vault_key = Fernet.generate_key()
        kek = get_kek(master_password)
        f = Fernet(kek)
        enc_vault_key = f.encrypt(raw_vault_key)
        with open(VAULT_KEY_FILE, "wb") as f_out:
            f_out.write(enc_vault_key)
        return raw_vault_key
    else:
        with open(VAULT_KEY_FILE, "rb") as f_in:
            enc_vault_key = f_in.read()
        kek = get_kek(master_password)
        f = Fernet(kek)
        try:
            return f.decrypt(enc_vault_key)
        except Exception:
            raise ValueError("Wrong master password: unable to decrypt vault key.")


def encrypt_password(password: str, key: bytes) -> bytes:
    return Fernet(key).encrypt(password.encode())


def decrypt_password(enc_pwd: bytes, key: bytes) -> str:
    return Fernet(key).decrypt(enc_pwd).decode()


def add_password(platform, username, password, key, email=None, mobile=None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    enc_pwd = encrypt_password(password, key)
    cur.execute("""
        INSERT INTO passwords (platform, username, email, mobile, password, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (platform, username, email, mobile, enc_pwd, datetime.now(), datetime.now()))
    conn.commit()
    conn.close()


def fetch_passwords(key, search_query=None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    if search_query:
        cur.execute("""
            SELECT id, platform, username, email, mobile, password, created_at, updated_at 
            FROM passwords 
            WHERE platform LIKE ? OR username LIKE ? OR email LIKE ?
        """, (f'%{search_query}%', f'%{search_query}%', f'%{search_query}%'))
    else:
        cur.execute("SELECT id, platform, username, email, mobile, password, created_at, updated_at FROM passwords")
    
    rows = cur.fetchall()
    conn.close()
    result = []
    
    for r in rows:
        try:
            pwd = decrypt_password(r[5], key)
            decryptable = True
        except Exception:
            pwd = "🔒 Undecryptable"
            decryptable = False
        
        result.append({
            "id": r[0],
            "platform": r[1],
            "username": r[2],
            "email": r[3],
            "mobile": r[4],
            "password": pwd,
            "created_at": r[6],
            "updated_at": r[7],
            "decryptable": decryptable
        })
    return result


def delete_password(record_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM passwords WHERE id=?", (record_id,))
    conn.commit()
    conn.close()


def get_stats():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM passwords")
    total = cur.fetchone()[0]
    conn.close()
    
    return {
        "total_passwords": total,
        "vault_encrypted": os.path.exists(VAULT_KEY_FILE)
    }
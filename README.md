 
# 🔐 SecureVault - Secure Password Manager

A highly secure password manager with military-grade encryption.

## 📁 Project Structure

```
SecureVault/
├── main.py                 # Main application entry
├── auth.py                 # Authentication & encryption
├── database.py             # Database operations
├── utils.py                # Utility functions
├── requirements.txt        # Dependencies
├── ui/
│   ├── __init__.py
│   ├── dashboard_ui.py    # Main dashboard
│   └── add_password_ui.py # Add/Edit password windows
└── data/                   # Created automatically
    ├── vault.db           # Encrypted passwords
    ├── vault.key          # Encryption key
    ├── master.key         # Master password hash
    ├── salt.bin           # Salt for encryption
    └── device.lock        # Device binding
```

## 🚀 Quick Setup

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python main.py
```

### 3. First Time Setup
- Create a master password (8+ characters)
- Remember it - there's NO password recovery!
- Restart the app and login

## ✨ Features

- 🔒 **AES-256 Encryption** - Military-grade security
- 🔑 **Master Password** - Single password for everything
- 💾 **Local Storage** - No cloud, complete privacy
- 🎨 **Dark UI** - Modern, clean interface
- 🔍 **Search** - Find passwords quickly
- 📋 **Copy to Clipboard** - One-click copy
- 🔐 **Password Generator** - Create strong passwords
- ⏰ **Auto-lock** - Locks after 5 minutes inactivity
- 🗑️ **Delete** - Remove passwords with confirmation

## 🔐 Security Features

- **PBKDF2** key derivation (200,000 iterations)
- **Device binding** - Vault bound to your device
- **Encrypted vault key** - Even if files are stolen, data is safe
- **No password recovery** - By design for maximum security

## ⚠️ Important Security Notes

### DO NOT Delete These Files:
- ❌ `data/vault.key` - Makes ALL passwords undecryptable
- ❌ `data/salt.bin` - Breaks encryption
- ❌ `data/master.key` - Loses master password
- ❌ `data/device.lock` - Breaks device binding

### Backup Your Data:
```bash
# Copy entire data folder
cp -r data/ backup/data_backup_$(date +%Y%m%d)/
```

## 📖 Usage

### Adding a Password
1. Click **➕ Add**
2. Enter platform, username, password
3. Enter email OR mobile (at least one required)
4. Click **Save**

### Finding a Password
1. Use search bar at top
2. Or scroll through the list
3. Click **👁** to show/hide password
4. Click **📋** to copy to clipboard

### Editing a Password
1. Click **✏** on the entry
2. Modify details
3. Click **Update**

### Deleting a Password
1. Click **🗑** on the entry
2. Confirm deletion

## 🛡️ Building EXE with Protection

The `simple_build.py` script creates a protected executable:

**What it does:**
- ✅ Obfuscates your code with PyArmor
- ✅ Makes functions/variables unreadable
- ✅ Encrypts strings
- ✅ Hard to reverse engineer
- ✅ Creates single .exe file

**Protection Level:** ⭐⭐⭐⭐ (Good)

**Time:** 2-3 minutes


**Never share:**
- ❌ Your data/ folder
- ❌ Your master password

## 🔧 Troubleshooting

### "Can't decrypt passwords"
- Check if `data/vault.key` exists
- Verify master password is correct
- Ensure you're on the same device


## 📝 License

Personal use only. Your data, your security.

## 🆘 Support

For issues:
1. Check troubleshooting section
2. Verify all files exist in data/
3. Ensure master password is correct

---

**🔒 Remember: Your master password is the key to everything. Don't lose it!**

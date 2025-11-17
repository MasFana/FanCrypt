# FANA Encryption Tool

A powerful Python-based encryption tool with AES-GCM encryption and a CLI dashboard. This project implements Call Graph based Integration Testing with a modular architecture.

## Features

- 🔐 **AES-GCM Encryption**: Industry-standard encryption using AES-256-GCM with PBKDF2 key derivation
- 📁 **In-Place Encryption**: Files are encrypted in their original location (no separate encrypted folder)
- 🔄 **Recursive Operations**: Encrypt/decrypt entire directories recursively
- 🎨 **CLI Dashboard**: Beautiful terminal interface with real-time status updates
- 📊 **Activity Logging**: Comprehensive logging of all operations
- 🧪 **Call Graph Integration**: Modular design ready for integration testing

## Project Structure

```
FanCrypt/
├── main.py                 # Entry point application
├── modules/
│   ├── __init__.py        # Package initializer
│   ├── crypto.py          # AES-GCM encryption module
│   ├── file_ops.py        # File operations module
│   └── dashboard.py       # CLI dashboard module
├── logs/                  # Application logs
│   └── app.log            # Main log file
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   Or install manually:
   ```bash
   pip install cryptography colorama
   ```

## Usage

### Running the Application

```bash
python main.py
```

### Main Menu Options

1. **Enkripsi Direktori Saat Ini** - Encrypt all files in the current directory recursively
2. **Dekripsi Direktori Saat Ini** - Decrypt all `.enc` files in the current directory recursively
3. **Ganti Target Direktori** - Change the target directory for operations
4. **Lihat Log Aktivitas** - View the last 10 log entries
0. **Keluar** - Exit the application

## How It Works

### Encryption Process

1. **Key Derivation**: Uses PBKDF2-HMAC-SHA256 with 480,000 iterations to derive a 256-bit AES key from the password
2. **Encryption**: Files are encrypted using AES-GCM mode with a 96-bit nonce
3. **In-Place Encryption**: Files are encrypted **in-place** (same location) with `.enc` extension added:
   - Original file: `document.txt` → Encrypted: `document.txt.enc`
   - Original file: `image.jpg` → Encrypted: `image.jpg.enc`
   - The encrypted file is saved in JSON format containing:
     - Ciphertext (hex encoded)
     - Nonce (hex encoded)
     - Salt (hex encoded)
4. **Original File**: The original file is **deleted** after successful encryption

### Decryption Process

1. **File Detection**: Only files with `.enc` extension can be decrypted
2. **Key Derivation**: Uses the same PBKDF2 process with the stored salt
3. **Decryption**: AES-GCM decrypts the file using the derived key and stored nonce
4. **In-Place Restoration**: Original file is restored **in the same location** and the `.enc` file is deleted:
   - Encrypted: `document.txt.enc` → Decrypted: `document.txt`
   - Encrypted: `image.jpg.enc` → Decrypted: `image.jpg`

## Module Architecture

### `modules/crypto.py` - CryptoManager

Handles all cryptographic operations:
- `derive_key()` - PBKDF2 key derivation
- `encrypt_data()` - Encrypt bytes data
- `decrypt_data()` - Decrypt encrypted data
- `encrypt_file()` - Encrypt a single file
- `decrypt_file()` - Decrypt a single file

### `modules/file_ops.py` - FileOperations

Handles file and directory operations:
- `get_directory_stats()` - Get directory statistics
- `encrypt_directory()` - Recursively encrypt directory
- `decrypt_directory()` - Recursively decrypt directory

### `modules/dashboard.py` - Dashboard

Provides CLI interface:
- `header()` - Display application header
- `show_status()` - Display system status
- `show_menu()` - Display main menu
- `show_encryption_result()` - Display encryption results
- `show_decryption_result()` - Display decryption results

## Call Graph Integration Testing

The modular architecture allows for comprehensive integration testing. Example test:

```python
# test_integration.py
import pytest
from pathlib import Path
from modules.crypto import crypto_manager
from modules.file_ops import file_ops

def test_full_integration_flow():
    """Test integrasi lengkap"""
    # 1. Buat file test
    test_file = Path("test_data.txt")
    test_file.write_text("Secret data")
    
    # 2. Enkripsi file
    crypto_manager.encrypt_file(test_file, "testpass123")
    assert test_file.with_suffix(".txt.enc").exists()
    
    # 3. Dekripsi file
    crypto_manager.decrypt_file(test_file.with_suffix(".txt.enc"), "testpass123")
    assert test_file.exists()
    assert test_file.read_text() == "Secret data"
    
    # Cleanup
    test_file.unlink()
```

## Security Considerations

1. **Password Strength**: Use strong passwords for encryption operations
2. **Key Management**: Keys are derived from passwords - never share passwords
3. **File Backup**: Always backup important files before encryption
4. **Log Files**: Log files may contain sensitive information - secure them appropriately

## File Format

### Encrypted File Format (`.enc`)

```json
{
  "ciphertext": "hex_encoded_ciphertext",
  "nonce": "hex_encoded_nonce",
  "salt": "hex_encoded_salt"
}
```

## Troubleshooting

### Common Issues

1. **Import Error**: Make sure all dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```

2. **Permission Errors**: Ensure you have read/write permissions in the target directory

3. **Decryption Fails**: Verify you're using the correct password used for encryption

## Development

### Adding New Features

The modular architecture makes it easy to extend:
- Add new encryption algorithms in `modules/crypto.py`
- Add file operation features in `modules/file_ops.py`
- Enhance UI in `modules/dashboard.py`

### Testing

Run integration tests:
```bash
pytest test_integration.py
```

## License

This project is provided as-is for educational and development purposes.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues and questions, please check the logs in `logs/app.log` for detailed error information.

---

**⚠️ Warning**: This tool permanently deletes original files after encryption. Always maintain backups of important data before using this tool.

**🔒 Security Note**: While this tool uses industry-standard encryption, proper key management and password security are your responsibility.


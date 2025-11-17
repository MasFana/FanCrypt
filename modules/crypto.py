# modules/crypto.py
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import os
import json
from pathlib import Path

class CryptoManager:
    def __init__(self):
        self.key_length = 32  # 256-bit
        self.nonce_length = 12  # 96-bit nonce
        self.salt_length = 16
        
    def derive_key(self, password: str, salt: bytes) -> bytes:
        """Derive AES key dari password menggunakan PBKDF2"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.key_length,
            salt=salt,
            iterations=480000,
            backend=default_backend()
        )
        return kdf.derive(password.encode())
    
    def encrypt_data(self, data: bytes, password: str) -> dict:
        """Enkripsi data dengan AES-GCM"""
        salt = os.urandom(self.salt_length)
        key = self.derive_key(password, salt)
        nonce = os.urandom(self.nonce_length)
        
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, data, None)
        
        return {
            'ciphertext': ciphertext.hex(),
            'nonce': nonce.hex(),
            'salt': salt.hex()
        }
    
    def decrypt_data(self, encrypted_data: dict, password: str) -> bytes:
        """Dekripsi data dengan AES-GCM"""
        try:
            salt = bytes.fromhex(encrypted_data['salt'])
            nonce = bytes.fromhex(encrypted_data['nonce'])
            ciphertext = bytes.fromhex(encrypted_data['ciphertext'])
            
            key = self.derive_key(password, salt)
            aesgcm = AESGCM(key)
            
            return aesgcm.decrypt(nonce, ciphertext, None)
        except Exception as e:
            raise ValueError(f"Dekripsi gagal: {str(e)}")
    
    def encrypt_file(self, file_path: Path, password: str) -> bool:
        """Enkripsi single file"""
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            
            encrypted = self.encrypt_data(data, password)
            
            # Simpan dengan ekstensi .enc
            output_path = file_path.with_suffix(file_path.suffix + '.enc')
            with open(output_path, 'w') as f:
                json.dump(encrypted, f)
            
            # Hapus file asli setelah enkripsi
            file_path.unlink()
            return True
            
        except Exception as e:
            raise Exception(f"Gagal enkripsi {file_path}: {str(e)}")
    
    def decrypt_file(self, file_path: Path, password: str) -> bool:
        """Dekripsi single file"""
        try:
            if not file_path.suffix == '.enc':
                raise ValueError("File bukan file terenkripsi (.enc)")
            
            with open(file_path, 'r') as f:
                encrypted = json.load(f)
            
            decrypted_data = self.decrypt_data(encrypted, password)
            
            # Kembalikan nama file asli dengan menghapus ekstensi .enc
            # Jika file adalah file.txt.enc, hasilnya adalah file.txt
            # Jika file adalah file.enc, hasilnya adalah file
            original_path = file_path.with_suffix('')
            with open(original_path, 'wb') as f:
                f.write(decrypted_data)
            
            # Hapus file .enc
            file_path.unlink()
            return True
            
        except Exception as e:
            raise Exception(f"Gagal dekripsi {file_path}: {str(e)}")

# Singleton instance
crypto_manager = CryptoManager()


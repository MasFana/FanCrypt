PROJECT METADATA
===============
Project Root: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt
Scan Date: 2025-11-17T09:00:44.592Z
Total Files: 10

DIRECTORY STRUCTURE
==================
/
  └── main.py
  └── README.md
  └── requirements.txt
/modules/
  └── crypto.py
  └── dashboard.py
  └── file_ops.py
  └── path_utils.py
  └── tabulate.py
  └── time_utils.py
  └── __init__.py

FILE CONTENTS
=============

================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\main.py
Relative Path: main.py
================================================================================

# main.py
import sys
import os
import logging
from pathlib import Path
from colorama import Fore, Style

# Get program directory (direktori dimana main.py berada)
PROGRAM_DIR = Path(__file__).parent.absolute()

# Tambahkan modules ke path
sys.path.append(str(PROGRAM_DIR))

from modules.dashboard import dashboard
from modules.file_ops import file_ops

# Setup logging dengan path absolut
logs_dir = PROGRAM_DIR / "logs"
logs_dir.mkdir(exist_ok=True)
log_file = logs_dir / "app.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(str(log_file)),
        logging.StreamHandler()
    ]
)

def main():
    """Main application loop - stateless dashboard"""
    # Inisialisasi direktori di program directory (bukan current working directory)
    logs_dir = PROGRAM_DIR / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Main loop - langsung ke dashboard tanpa login
    # Target directory adalah current working directory (bukan program directory)
    target_directory = Path.cwd()
    
    while True:
        dashboard.clear_screen()
        dashboard.header()
        dashboard.show_time_info()
        dashboard.show_path_info(target_directory)
        dashboard.show_status(target_directory)
        dashboard.show_menu()
        
        try:
            choice = input(Fore.CYAN + Style.BRIGHT + "\n🎯 Pilih menu [0-4]: " + Style.RESET_ALL).strip()
            
            if choice == "1":
                # Enkripsi direktori
                password = dashboard.input_password()
                print(Fore.YELLOW + f"\n🔒 Memulai enkripsi direktori: {target_directory}")
                print(Fore.YELLOW + "─" * 80)
                stats = file_ops.encrypt_directory(target_directory, password)
                dashboard.show_encryption_result(stats)
                input(Fore.WHITE + "\nTekan Enter untuk melanjutkan...")
                
            elif choice == "2":
                # Dekripsi direktori
                password = dashboard.input_password()
                print(Fore.YELLOW + f"\n🔓 Memulai dekripsi direktori: {target_directory}")
                print(Fore.YELLOW + "─" * 80)
                stats = file_ops.decrypt_directory(target_directory, password)
                dashboard.show_decryption_result(stats)
                input(Fore.WHITE + "\nTekan Enter untuk melanjutkan...")
                
            elif choice == "3":
                # Ganti direktori target
                target_directory = dashboard.input_directory()
                print(Fore.GREEN + f"✅ Direktori target diubah: {target_directory}")
                input(Fore.WHITE + "\nTekan Enter untuk melanjutkan...")
                
            elif choice == "4":
                # Lihat log - gunakan path absolut dari program directory
                log_path = PROGRAM_DIR / "logs" / "app.log"
                if log_path.exists():
                    print(Fore.YELLOW + "\n📋 LOG AKTIVITAS (10 baris terakhir):")
                    print("─" * 80)
                    with open(log_path, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        for line in lines[-10:]:
                            print(line.strip())
                else:
                    print(Fore.RED + "❌ Log file tidak ditemukan!")
                input(Fore.WHITE + "\nTekan Enter untuk melanjutkan...")
                
            elif choice == "0":
                # Keluar
                print(Fore.YELLOW + "\n👋 Terima kasih telah menggunakan FANA Encryption Tool!")
                break
                
            else:
                print(Fore.RED + "\n❌ Pilihan tidak valid!")
                input(Fore.WHITE + "Tekan Enter untuk melanjutkan...")
                
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n\n⚠️  Program dihentikan oleh user")
            break
        except Exception as e:
            logging.error(f"Error in main loop: {str(e)}")
            print(Fore.RED + f"\n❌ Terjadi error: {str(e)}")
            input(Fore.WHITE + "Tekan Enter untuk melanjutkan...")

if __name__ == "__main__":
    try:
        from colorama import Fore, Style
        main()
    except ImportError:
        print("❌ Installing required packages...")
        os.system("pip install cryptography colorama")
        print("✅ Packages installed. Please run again.")
        sys.exit(0)


================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\modules\crypto.py
Relative Path: modules\crypto.py
================================================================================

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



================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\modules\dashboard.py
Relative Path: modules\dashboard.py
================================================================================

# modules/dashboard.py
from pathlib import Path
import platform
import os
from colorama import init, Fore, Back, Style
from getpass import getpass
from .file_ops import file_ops
from .time_utils import time_utils
from .path_utils import path_utils
from .tabulate import tabulate

init(autoreset=True)

class Dashboard:
    """Dashboard modular untuk encryption tool - stateless dengan styling cantik"""
    
    def __init__(self):
        self.width = 80
        # Box drawing characters untuk styling
        self.box_top = "╔" + "═" * (self.width - 2) + "╗"
        self.box_bottom = "╚" + "═" * (self.width - 2) + "╝"
        self.box_side = "║"
        self.box_separator = "╠" + "═" * (self.width - 2) + "╣"
        self.box_middle = "║"
        self.box_horizontal = "═" * (self.width - 2)
    
    def clear_screen(self):
        """Bersihkan layar"""
        if platform.system() == "Windows":
            os.system('cls')
        else:
            os.system('clear')
    
    def _strip_ansi(self, text: str) -> str:
        """Hapus ANSI color codes untuk menghitung panjang visual"""
        import re
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        return ansi_escape.sub('', text)
    
    def _get_visual_length(self, text: str) -> int:
        """Get panjang visual text tanpa ANSI codes"""
        return len(self._strip_ansi(text))
    
    def _print_box_line(self, text: str, color: str = Fore.WHITE, align: str = "left", padding_left: int = 0):
        """Print line dalam box dengan alignment yang rapi - tanpa vertical line"""
        # Padding untuk konten (width - 1 untuk 1 spasi di awal)
        content_width = self.width - 1
        
        # Hitung panjang visual text SEBELUM padding (tanpa color codes)
        original_visual_length = self._get_visual_length(text)
        
        # Tambahkan padding kiri jika diperlukan
        if padding_left > 0:
            text = " " * padding_left + text
        
        # Hitung panjang visual text SETELAH padding kiri
        visual_length = self._get_visual_length(text)
        
        # Pastikan tidak melebihi content_width
        if visual_length > content_width:
            # Truncate jika terlalu panjang
            text_stripped = self._strip_ansi(text)
            if len(text_stripped) > content_width:
                text_stripped = text_stripped[:content_width - 3] + "..."
                # Rebuild text dengan color codes (simplified)
                text = text_stripped
                visual_length = len(text_stripped)
        
        # Sesuaikan text berdasarkan alignment
        if align == "center":
            # Center dengan mempertimbangkan panjang visual
            padding_needed = content_width - visual_length
            if padding_needed > 0:
                left_pad = padding_needed // 2
                right_pad = padding_needed - left_pad
                text = " " * left_pad + text + " " * right_pad
        elif align == "right":
            # Right align dengan mempertimbangkan panjang visual
            padding_needed = content_width - visual_length
            if padding_needed > 0:
                text = " " * padding_needed + text
        else:
            # Left align - pastikan bagian kanan juga rapi dengan padding
            padding_needed = content_width - visual_length
            if padding_needed > 0:
                text = text + " " * padding_needed
        
        # Print tanpa vertical line, hanya dengan padding
        print(f" {color}{text}{Style.RESET_ALL}")
    
    def _print_separator(self):
        """Print separator line"""
        print(Fore.CYAN + self.box_separator)
    
    def header(self):
        """Tampilkan header dashboard dengan styling cantik"""
        print(Fore.CYAN + self.box_top)
        self._print_box_line("FANA ENCRYPTION TOOL - Dashboard", Fore.CYAN + Style.BRIGHT, "center")
        print(Fore.CYAN + self.box_separator)
    
    def show_time_info(self):
        """Tampilkan informasi waktu menggunakan time_utils module dengan styling cantik"""
        time_info = time_utils.get_time_info()
        
        self._print_box_line("🕐 INFORMASI WAKTU", Fore.YELLOW + Style.BRIGHT, "center")
        self._print_separator()
        
        # Format tanggal yang lebih cantik
        date_str = f"{time_info['day']:02d} {time_info['month_name']} {time_info['year']}"
        time_str = f"{time_info['hour']:02d}:{time_info['minute']:02d}:{time_info['second']:02d}"
        
        self._print_box_line(f"📅 {Fore.GREEN}Tanggal:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{date_str}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_box_line(f"🕒 {Fore.GREEN}Waktu:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{time_str}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_box_line(f"📆 {Fore.GREEN}Hari:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{time_info['weekday_name']}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_box_line(f"⏰ {Fore.GREEN}Format Lengkap:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{time_info['formatted']}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_separator()
    
    def show_path_info(self, target_dir: Path = None):
        """Tampilkan informasi path menggunakan path_utils module dengan styling cantik"""
        if target_dir is None:
            target_dir = Path.cwd()
        
        path_info = path_utils.get_path_info(target_dir)
        path_size = path_utils.get_path_size(target_dir)
        
        self._print_box_line("📁 INFORMASI PATH", Fore.YELLOW + Style.BRIGHT, "center")
        self._print_separator()
        
        # Format path dengan truncation jika terlalu panjang
        display_path = path_utils.format_path_display(target_dir, 65)
        
        self._print_box_line(f"📍 {Fore.GREEN}Path Saat Ini:{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_box_line(f"{Fore.CYAN + Style.BRIGHT}{display_path}{Style.RESET_ALL}", Fore.CYAN, "left", 6)
        
        if path_size['type'] == 'directory':
            size_display = f"{path_size['size_mb']:.2f} MB" if path_size['size_mb'] > 0 else f"{path_size['size_kb']:.2f} KB"
            self._print_box_line(f"📊 {Fore.GREEN}Ukuran Total:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{size_display}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
            self._print_box_line(f"📄 {Fore.GREEN}Jumlah File:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{path_size['file_count']}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        
        self._print_separator()
    
    def show_status(self, target_dir: Path = None):
        """Tampilkan status sistem - stateless dengan styling cantik"""
        stats = file_ops.get_directory_stats(target_dir)
        
        self._print_box_line("📊 STATUS SISTEM", Fore.YELLOW + Style.BRIGHT, "center")
        self._print_separator()
        
        self._print_box_line(f"📂 {Fore.GREEN}Total Sub-Direktori:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{stats['total_dirs']}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_box_line(f"📄 {Fore.GREEN}Total File:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{stats['total_files']}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_box_line(f"🔒 {Fore.GREEN}File Terenkripsi:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{stats['encrypted_files']}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_box_line(f"📃 {Fore.GREEN}File Belum Terenkripsi:{Style.RESET_ALL} {Fore.WHITE + Style.BRIGHT}{stats['plain_files']}{Style.RESET_ALL}", Fore.WHITE, "left", 2)
        
        # Status enkripsi dengan styling
        encryption_rate = (stats['encrypted_files'] / stats['total_files'] * 100) if stats['total_files'] > 0 else 0
        if encryption_rate == 100:
            status = Fore.GREEN + Style.BRIGHT + "✅ FULLY ENCRYPTED"
        elif encryption_rate > 0:
            status = Fore.YELLOW + Style.BRIGHT + "⚠️ PARTIALLY ENCRYPTED"
        else:
            status = Fore.RED + Style.BRIGHT + "❌ NOT ENCRYPTED"
        
        self._print_box_line(f"📈 {Fore.GREEN}Status Enkripsi:{Style.RESET_ALL} {status} {Fore.WHITE}({encryption_rate:.1f}%){Style.RESET_ALL}", Fore.WHITE, "left", 2)
        self._print_separator()
    
    def show_menu(self):
        """Tampilkan menu utama menggunakan tabulate module untuk layout yang lebih rapi"""
        # Menu items dengan format: (number, text, text_color, number_color)
        menu_items = [
            ("1", "Enkripsi Direktori", Fore.GREEN + Style.BRIGHT, Fore.BLUE),
            ("2", "Dekripsi Direktori", Fore.GREEN + Style.BRIGHT, Fore.BLUE),
            ("3", "Ganti Target Direktori", Fore.YELLOW + Style.BRIGHT, Fore.BLUE),
            ("4", "Lihat Log Aktivitas", Fore.CYAN + Style.BRIGHT, Fore.BLUE),
            ("0", "Keluar", Fore.RED + Style.BRIGHT, Fore.RED),
        ]
        
        # Gunakan tabulate module untuk format menu
        tabulate.print_menu("🎯 MENU UTAMA", menu_items, Fore.CYAN)
    
    def show_encryption_result(self, stats: dict):
        """Tampilkan hasil enkripsi dengan styling cantik"""
        print(Fore.GREEN + Style.BRIGHT + "\n" + "═" * self.width)
        print(Fore.GREEN + Style.BRIGHT + "✅ ENKRIPSI SELESAI!".center(self.width))
        print(Fore.GREEN + "═" * self.width + Style.RESET_ALL)
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} Sukses: {Fore.WHITE + Style.BRIGHT}{stats['success']}{Style.RESET_ALL} file")
        print(f"{Fore.YELLOW}⊘{Style.RESET_ALL} Dilewati: {Fore.WHITE}{stats.get('skipped', 0)}{Style.RESET_ALL} file (file program)")
        print(f"{Fore.RED}✗{Style.RESET_ALL} Gagal: {Fore.WHITE + Style.BRIGHT}{stats['failed']}{Style.RESET_ALL} file")
        
        if stats['errors']:
            print(Fore.RED + "\n❌ Error Details:")
            for error in stats['errors'][:3]:
                print(f"   {Fore.RED}•{Style.RESET_ALL} {error}")
    
    def show_decryption_result(self, stats: dict):
        """Tampilkan hasil dekripsi dengan styling cantik"""
        print(Fore.GREEN + Style.BRIGHT + "\n" + "═" * self.width)
        print(Fore.GREEN + Style.BRIGHT + "✅ DEKRIPSI SELESAI!".center(self.width))
        print(Fore.GREEN + "═" * self.width + Style.RESET_ALL)
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} Sukses: {Fore.WHITE + Style.BRIGHT}{stats['success']}{Style.RESET_ALL} file")
        print(f"{Fore.RED}✗{Style.RESET_ALL} Gagal: {Fore.WHITE + Style.BRIGHT}{stats['failed']}{Style.RESET_ALL} file")
        
        if stats['errors']:
            print(Fore.RED + "\n❌ Error Details:")
            for error in stats['errors'][:3]:
                print(f"   {Fore.RED}•{Style.RESET_ALL} {error}")
    
    def input_password(self) -> str:
        """Input password aman dengan styling"""
        print(f"\n{Fore.YELLOW + Style.BRIGHT}🔑 MASUKKAN PASSWORD{Style.RESET_ALL}")
        print(Fore.YELLOW + "─" * self.width)
        return getpass(Fore.YELLOW + "Password: " + Style.RESET_ALL)
    
    def input_directory(self) -> Path:
        """Input direktori target dengan styling"""
        print(f"\n{Fore.YELLOW + Style.BRIGHT}📁 MASUKKAN PATH DIREKTORI{Style.RESET_ALL}")
        print(Fore.YELLOW + "─" * self.width)
        while True:
            path = input(Fore.CYAN + "Path: " + Style.RESET_ALL).strip()
            if not path:
                return Path.cwd()
            
            is_valid, path_obj, error_msg = path_utils.validate_path(path)
            if is_valid and path_obj.is_dir():
                return path_obj
            else:
                print(Fore.RED + f"❌ {error_msg or 'Direktori tidak ditemukan!'}")

# Singleton instance
dashboard = Dashboard()


================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\modules\file_ops.py
Relative Path: modules\file_ops.py
================================================================================

# modules/file_ops.py
from pathlib import Path
from .crypto import crypto_manager
import logging

class FileOperations:
    def __init__(self):
        # Get program directory (self directory) - direktori dimana program disimpan
        # Ini adalah direktori yang berisi main.py dan modules/
        self.program_dir = Path(__file__).parent.parent.absolute()
        self.logger = logging.getLogger(__name__)
    
    def _should_exclude(self, file_path: Path, base_dir: Path) -> bool:
        """
        Cek apakah file/direktori harus dikecualikan dari enkripsi.
        Hanya mengecualikan file yang berada dalam direktori program (dimana main.py berada).
        Tidak mengecualikan berdasarkan ekstensi file.
        """
        try:
            file_path_abs = file_path.absolute()
            program_dir_abs = self.program_dir.absolute()
            
            # Cek apakah file_path berada dalam atau sama dengan program_dir
            # Menggunakan relative_to untuk mengecek apakah file berada dalam hierarchy program_dir
            try:
                file_path_abs.relative_to(program_dir_abs)
                # Jika berhasil, berarti file_path berada dalam program_dir
                # File program harus dikecualikan dari enkripsi
                self.logger.debug(f"File dikecualikan (file program): {file_path}")
                return True
            except ValueError:
                # Jika ValueError, berarti file_path tidak dalam program_dir
                # File ini boleh dienkripsi
                return False
        except Exception as e:
            self.logger.error(f"Error checking program_dir exclusion: {e}")
            # Jika terjadi error, lebih aman untuk mengecualikan file
            return True
    
    def get_directory_stats(self, target_dir: Path = None) -> dict:
        """Get stats dari direktori"""
        if target_dir is None:
            target_dir = Path.cwd()
        
        try:
            all_items = list(target_dir.rglob("*"))
            files = [f for f in all_items if f.is_file()]
            dirs = [d for d in all_items if d.is_dir()]
            
            # Hitung file terenkripsi
            encrypted_files = [f for f in files if f.suffix == '.enc']
            
            return {
                'total_files': len(files),
                'total_dirs': len(dirs),
                'encrypted_files': len(encrypted_files),
                'plain_files': len(files) - len(encrypted_files),
                'target_dir': str(target_dir)
            }
        except Exception as e:
            self.logger.error(f"Gagal get stats: {str(e)}")
            return {
                'total_files': 0,
                'total_dirs': 0,
                'encrypted_files': 0,
                'plain_files': 0,
                'target_dir': str(target_dir)
            }
    
    def encrypt_directory(self, directory: Path, password: str) -> dict:
        """Enkripsi semua file dalam direktori rekursif (kecuali file program)"""
        stats = {
            'success': 0,
            'failed': 0,
            'skipped': 0,
            'errors': []
        }
        
        try:
            if not directory.is_dir():
                raise ValueError(f"{directory} bukan direktori")
            
            for file_path in directory.rglob("*"):
                if file_path.is_file() and not file_path.suffix == '.enc':
                    # Skip file yang harus dikecualikan
                    if self._should_exclude(file_path, directory):
                        stats['skipped'] += 1
                        self.logger.info(f"Dilewati (file program): {file_path}")
                        continue
                    
                    try:
                        crypto_manager.encrypt_file(file_path, password)
                        stats['success'] += 1
                        self.logger.info(f"Terenkripsi: {file_path}")
                    except Exception as e:
                        stats['failed'] += 1
                        stats['errors'].append(f"{file_path}: {str(e)}")
                        self.logger.error(f"Gagal enkripsi {file_path}: {str(e)}")
            
            return stats
            
        except Exception as e:
            stats['errors'].append(f"Fatal error: {str(e)}")
            return stats
    
    def decrypt_directory(self, directory: Path, password: str) -> dict:
        """Dekripsi semua file .enc dalam direktori rekursif"""
        stats = {
            'success': 0,
            'failed': 0,
            'errors': []
        }
        
        try:
            if not directory.is_dir():
                raise ValueError(f"{directory} bukan direktori")
            
            for file_path in directory.rglob("*.enc"):
                if file_path.is_file():
                    try:
                        crypto_manager.decrypt_file(file_path, password)
                        stats['success'] += 1
                        self.logger.info(f"Didekripsi: {file_path}")
                    except Exception as e:
                        stats['failed'] += 1
                        stats['errors'].append(f"{file_path}: {str(e)}")
                        self.logger.error(f"Gagal dekripsi {file_path}: {str(e)}")
            
            return stats
            
        except Exception as e:
            stats['errors'].append(f"Fatal error: {str(e)}")
            return stats

# Singleton instance
file_ops = FileOperations()



================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\modules\path_utils.py
Relative Path: modules\path_utils.py
================================================================================

# modules/path_utils.py
from pathlib import Path
import os

class PathUtils:
    """Utility class untuk operasi path - modular untuk testing"""
    
    @staticmethod
    def get_current_path() -> Path:
        """Get current working directory"""
        return Path.cwd()
    
    @staticmethod
    def get_current_path_string() -> str:
        """Get current path sebagai string"""
        return str(Path.cwd())
    
    @staticmethod
    def get_absolute_path(path: Path = None) -> str:
        """Get absolute path dari path yang diberikan"""
        if path is None:
            path = Path.cwd()
        return str(path.absolute())
    
    @staticmethod
    def get_path_info(path: Path = None) -> dict:
        """Get informasi lengkap tentang path"""
        if path is None:
            path = Path.cwd()
        
        path_obj = Path(path)
        abs_path = path_obj.absolute()
        
        return {
            'current': str(path_obj),
            'absolute': str(abs_path),
            'exists': path_obj.exists(),
            'is_dir': path_obj.is_dir(),
            'is_file': path_obj.is_file(),
            'parent': str(path_obj.parent),
            'name': path_obj.name,
            'stem': path_obj.stem,
            'suffix': path_obj.suffix,
            'parts': list(path_obj.parts),
            'drive': path_obj.drive if hasattr(path_obj, 'drive') else '',
        }
    
    @staticmethod
    def validate_path(path_str: str) -> tuple[bool, Path | None, str]:
        """Validasi path dan return (is_valid, path_object, error_message)"""
        try:
            path = Path(path_str)
            if path.exists():
                return (True, path, "")
            else:
                return (False, None, f"Path tidak ditemukan: {path_str}")
        except Exception as e:
            return (False, None, f"Error validasi path: {str(e)}")
    
    @staticmethod
    def get_path_size(path: Path = None) -> dict:
        """Get ukuran path (untuk file) atau total size (untuk direktori)"""
        if path is None:
            path = Path.cwd()
        
        path_obj = Path(path)
        
        if path_obj.is_file():
            size = path_obj.stat().st_size
            return {
                'size_bytes': size,
                'size_kb': round(size / 1024, 2),
                'size_mb': round(size / (1024 * 1024), 2),
                'type': 'file'
            }
        elif path_obj.is_dir():
            total_size = 0
            file_count = 0
            try:
                for file_path in path_obj.rglob('*'):
                    if file_path.is_file():
                        total_size += file_path.stat().st_size
                        file_count += 1
            except:
                pass
            
            return {
                'size_bytes': total_size,
                'size_kb': round(total_size / 1024, 2),
                'size_mb': round(total_size / (1024 * 1024), 2),
                'file_count': file_count,
                'type': 'directory'
            }
        else:
            return {
                'size_bytes': 0,
                'size_kb': 0,
                'size_mb': 0,
                'type': 'unknown'
            }
    
    @staticmethod
    def format_path_display(path: Path, max_length: int = 60) -> str:
        """Format path untuk display dengan truncation jika terlalu panjang"""
        path_str = str(path.absolute())
        if len(path_str) <= max_length:
            return path_str
        else:
            # Truncate dari awal dengan "..."
            return "..." + path_str[-(max_length - 3):]

# Singleton instance
path_utils = PathUtils()





================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\modules\tabulate.py
Relative Path: modules\tabulate.py
================================================================================

# modules/tabulate.py
"""
Module untuk formatting tabel dan menu dengan alignment yang rapi
Modular untuk call graph integration testing
"""
from colorama import Fore, Style

class Tabulate:
    """Class untuk formatting tabel dan menu dengan alignment otomatis"""
    
    def __init__(self, width: int = 80):
        self.width = width
        self.box_top = "╔" + "═" * (width - 2) + "╗"
        self.box_bottom = "╚" + "═" * (width - 2) + "╝"
        self.box_middle = "║"
        self.box_separator = "╠" + "═" * (width - 2) + "╣"
    
    def _strip_ansi(self, text: str) -> str:
        """Hapus ANSI color codes untuk menghitung panjang visual"""
        import re
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        return ansi_escape.sub('', text)
    
    def _get_visual_length(self, text: str) -> int:
        """Get panjang visual text tanpa ANSI codes"""
        return len(self._strip_ansi(text))
    
    def format_menu_item(self, number: str, text: str, color: str = Fore.WHITE, 
                        number_color: str = Fore.BLUE, padding_left: int = 2) -> str:
        """Format menu item dengan alignment yang rapi - tanpa vertical line"""
        # Format: [num] text
        number_formatted = f"{number_color}{Style.BRIGHT}{number}{Style.RESET_ALL}"
        text_formatted = f"{color}{text}{Style.RESET_ALL}"
        menu_text = f"[{number_formatted}] {text_formatted}"
        
        # Hitung panjang visual
        visual_length = self._get_visual_length(menu_text)
        # Content width = width - 1 (untuk 1 spasi di awal, tanpa vertical line)
        content_width = self.width - 1
        
        # Tambahkan padding kiri
        if padding_left > 0:
            menu_text = " " * padding_left + menu_text
            visual_length += padding_left
        
        # Tambahkan padding kanan untuk alignment
        padding_needed = content_width - visual_length
        if padding_needed > 0:
            menu_text = menu_text + " " * padding_needed
        
        return menu_text
    
    def format_box_line(self, text: str, color: str = Fore.WHITE, 
                       align: str = "left", padding_left: int = 0) -> str:
        """Format line dalam box dengan alignment - tanpa vertical line"""
        content_width = self.width - 1
        
        # Tambahkan padding kiri
        if padding_left > 0:
            text = " " * padding_left + text
        
        # Hitung panjang visual
        visual_length = self._get_visual_length(text)
        
        # Sesuaikan berdasarkan alignment
        if align == "center":
            padding_needed = content_width - visual_length
            left_pad = padding_needed // 2
            right_pad = padding_needed - left_pad
            text = " " * left_pad + text + " " * right_pad
        elif align == "right":
            padding_needed = content_width - visual_length
            text = " " * padding_needed + text
        else:
            padding_needed = content_width - visual_length
            text = text + " " * padding_needed
        
        # Return tanpa vertical line
        return f" {color}{text}{Style.RESET_ALL}"
    
    def format_menu(self, title: str, menu_items: list, title_color: str = Fore.CYAN) -> list:
        """Format menu lengkap dengan title dan items"""
        lines = []
        
        # Title
        title_line = self.format_box_line(title, title_color + Style.BRIGHT, "center")
        lines.append(title_line)
        
        # Separator
        lines.append(f"{Fore.CYAN}{self.box_separator}")
        
        # Menu items
        for item in menu_items:
            if isinstance(item, tuple) and len(item) >= 2:
                num = item[0]
                text = item[1]
                color = item[2] if len(item) > 2 else Fore.WHITE
                num_color = item[3] if len(item) > 3 else Fore.BLUE
                
                # Format menu item - sudah include padding
                menu_line = self.format_menu_item(num, text, color, num_color, padding_left=2)
                # Print tanpa vertical line
                lines.append(f" {menu_line}")
            else:
                # Jika bukan tuple, treat as plain text
                line = self.format_box_line(str(item), Fore.WHITE, "left", 2)
                lines.append(line)
        
        # Separator
        lines.append(f"{Fore.CYAN}{self.box_separator}")
        
        return lines
    
    def print_menu(self, title: str, menu_items: list, title_color: str = Fore.CYAN):
        """Print menu lengkap"""
        lines = self.format_menu(title, menu_items, title_color)
        for line in lines:
            print(line)
        print(f"{Fore.CYAN}{self.box_bottom}")
    
    def format_table_row(self, columns: list, widths: list = None, 
                        alignments: list = None, padding: int = 1) -> str:
        """Format table row dengan multiple columns"""
        if widths is None:
            # Auto-calculate widths based on content
            widths = []
            for col in columns:
                visual_len = self._get_visual_length(str(col))
                widths.append(visual_len + padding * 2)
        
        if alignments is None:
            alignments = ["left"] * len(columns)
        
        formatted_cols = []
        for i, col in enumerate(columns):
            col_str = str(col)
            visual_len = self._get_visual_length(col_str)
            width = widths[i] if i < len(widths) else visual_len + padding * 2
            align = alignments[i] if i < len(alignments) else "left"
            
            if align == "center":
                padding_needed = width - visual_len
                left_pad = padding_needed // 2
                right_pad = padding_needed - left_pad
                formatted = " " * left_pad + col_str + " " * right_pad
            elif align == "right":
                padding_needed = width - visual_len
                formatted = " " * padding_needed + col_str
            else:
                padding_needed = width - visual_len
                formatted = col_str + " " * padding_needed
            
            formatted_cols.append(formatted)
        
        return " ".join(formatted_cols)

# Singleton instance
tabulate = Tabulate()



================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\modules\time_utils.py
Relative Path: modules\time_utils.py
================================================================================

# modules/time_utils.py
from datetime import datetime
import locale

class TimeUtils:
    """Utility class untuk operasi waktu dan tanggal - modular untuk testing"""
    
    @staticmethod
    def get_current_datetime() -> datetime:
        """Get current datetime object"""
        return datetime.now()
    
    @staticmethod
    def get_current_time_string(format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
        """Get current time sebagai string dengan format"""
        return datetime.now().strftime(format_str)
    
    @staticmethod
    def get_year() -> int:
        """Get current year"""
        return datetime.now().year
    
    @staticmethod
    def get_month() -> int:
        """Get current month (1-12)"""
        return datetime.now().month
    
    @staticmethod
    def get_day() -> int:
        """Get current day of month"""
        return datetime.now().day
    
    @staticmethod
    def get_hour() -> int:
        """Get current hour (0-23)"""
        return datetime.now().hour
    
    @staticmethod
    def get_minute() -> int:
        """Get current minute"""
        return datetime.now().minute
    
    @staticmethod
    def get_second() -> int:
        """Get current second"""
        return datetime.now().second
    
    @staticmethod
    def get_weekday() -> int:
        """Get weekday (0=Monday, 6=Sunday)"""
        return datetime.now().weekday()
    
    @staticmethod
    def get_weekday_name(locale_str: str = "id_ID") -> str:
        """Get weekday name dalam bahasa Indonesia"""
        try:
            locale.setlocale(locale.LC_TIME, locale_str)
        except:
            pass  # Fallback ke default
        
        weekdays = {
            0: "Senin",
            1: "Selasa", 
            2: "Rabu",
            3: "Kamis",
            4: "Jumat",
            5: "Sabtu",
            6: "Minggu"
        }
        return weekdays.get(datetime.now().weekday(), "Unknown")
    
    @staticmethod
    def get_month_name(locale_str: str = "id_ID") -> str:
        """Get month name dalam bahasa Indonesia"""
        try:
            locale.setlocale(locale.LC_TIME, locale_str)
        except:
            pass  # Fallback ke default
        
        months = {
            1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
            5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
            9: "September", 10: "Oktober", 11: "November", 12: "Desember"
        }
        return months.get(datetime.now().month, "Unknown")
    
    @staticmethod
    def get_formatted_date(format_str: str = "%d %B %Y") -> str:
        """Get formatted date string"""
        return datetime.now().strftime(format_str)
    
    @staticmethod
    def get_time_info() -> dict:
        """Get semua informasi waktu dalam dictionary"""
        dt = datetime.now()
        return {
            'datetime': dt,
            'year': dt.year,
            'month': dt.month,
            'day': dt.day,
            'hour': dt.hour,
            'minute': dt.minute,
            'second': dt.second,
            'weekday': dt.weekday(),
            'weekday_name': TimeUtils.get_weekday_name(),
            'month_name': TimeUtils.get_month_name(),
            'formatted': dt.strftime("%Y-%m-%d %H:%M:%S")
        }

# Singleton instance
time_utils = TimeUtils()





================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\modules\__init__.py
Relative Path: modules\__init__.py
================================================================================



================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\README.md
Relative Path: README.md
================================================================================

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



================================================================================
Absolute Path: c:\Users\Advan\Documents\Git\vibeCoding\FanCrypt\requirements.txt
Relative Path: requirements.txt
================================================================================

cryptography>=41.0.0
colorama>=0.4.6






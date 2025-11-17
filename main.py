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

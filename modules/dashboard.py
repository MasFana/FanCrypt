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

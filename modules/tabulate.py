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


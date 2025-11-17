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




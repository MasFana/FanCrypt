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


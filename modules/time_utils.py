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





import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "db.sqlite3"

BACKUP_DIR = BASE_DIR / "backups"
BACKUP_DIR.mkdir(exist_ok=True)

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

backup_file = BACKUP_DIR / f"db_backup_{timestamp}.sqlite3"

try:
    if not DB_PATH.exists():
        raise FileNotFoundError("Database file not found!")

    with sqlite3.connect(DB_PATH) as source:
        with sqlite3.connect(backup_file) as destination:
            source.backup(destination)

    print("Database backup successful!")
    print(f"Backup saved at: {backup_file}")

except Exception as error:
    print("Database backup failed!")
    print(error)

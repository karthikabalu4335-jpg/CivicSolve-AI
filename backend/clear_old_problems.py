import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(
    BASE_DIR, "database", "civicsolve.db"
)

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

connection = sqlite3.connect(DATABASE_PATH)

cursor = connection.cursor()

cursor.execute("SELECT COUNT(*) FROM problems")
old_count = cursor.fetchone()[0]

cursor.execute("DELETE FROM problems")

cursor.execute(
    "DELETE FROM sqlite_sequence WHERE name = 'problems'"
)

connection.commit()
connection.close()

if os.path.exists(UPLOAD_FOLDER):
    for filename in os.listdir(UPLOAD_FOLDER):
        file_path = os.path.join(UPLOAD_FOLDER, filename)

        if os.path.isfile(file_path):
            os.remove(file_path)

print(f"Deleted {old_count} old community problems.")
print("Old problem photos deleted.")
print("Student and Officer accounts preserved.")
print("CivicSolve AI is ready for fresh submissions!")
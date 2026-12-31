from database.db import get_db_connection
from werkzeug.security import generate_password_hash

DEPARTMENTS = {
    "1": "Water Department",
    "2": "Sanitation Department",
    "3": "Roads Department",
    "4": "Electricity Department"
}

print("\n===== CIVICSOLVE AI - ADMIN =====")
print("\nSelect Officer Department:")

for number, department in DEPARTMENTS.items():
    print(f"{number}. {department}")

choice = input("\nEnter department number: ").strip()

if choice not in DEPARTMENTS:
    print("Invalid department selection.")
    raise SystemExit

department = DEPARTMENTS[choice]

name = input("Enter Officer Name: ").strip()
email = input("Enter Officer Email: ").strip().lower()
password = input("Create Officer Password: ").strip()

if not name or not email or len(password) < 6:
    print("Please enter valid details. Password must have at least 6 characters.")
    raise SystemExit

connection = get_db_connection()

try:
    existing_user = connection.execute(
        "SELECT id, role FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if existing_user:
        if existing_user["role"] != "officer":
            print("This email belongs to a non-officer account.")
        else:
            connection.execute(
                """
                UPDATE users
                SET name = ?, password = ?, department = ?, api_token = NULL
                WHERE id = ?
                """,
                (
                    name,
                    generate_password_hash(password),
                    department,
                    existing_user["id"]
                )
            )
            connection.commit()
            print("Existing officer account updated successfully!")

    else:
        connection.execute(
            """
            INSERT INTO users
            (name, email, password, role, department)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                email,
                generate_password_hash(password),
                "officer",
                department
            )
        )

        connection.commit()
        print("Officer account created successfully!")

    print("Assigned Department:", department)

except Exception as error:
    print("Officer account operation failed:", error)

finally:
    connection.close()
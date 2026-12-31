
import sqlite3
from datetime import date, datetime

# =====================================
# DATABASE CONNECTION
# =====================================

connection = sqlite3.connect("career_companion.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL,
    role TEXT NOT NULL,
    status TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_name TEXT NOT NULL UNIQUE,
    current_level INTEGER NOT NULL,
    target_level INTEGER NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS learning (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    activity TEXT NOT NULL,
    duration INTEGER NOT NULL,
    activity_date TEXT NOT NULL
)
""")

connection.commit()


# =====================================
# INTERNSHIP MANAGEMENT
# =====================================

def add_application():
    company = input("Enter company name: ").strip()
    role = input("Enter job role: ").strip()

    if not company or not role:
        print("Company name and role cannot be empty!")
        return

    cursor.execute("""
        SELECT id FROM applications
        WHERE LOWER(company) = LOWER(?)
        AND LOWER(role) = LOWER(?)
    """, (company, role))

    if cursor.fetchone():
        print("This company and job role already exist!")
        return

    cursor.execute("""
        INSERT INTO applications (company, role, status)
        VALUES (?, ?, ?)
    """, (company, role, "Applied"))

    connection.commit()
    print("Application added successfully!")


def view_applications():
    cursor.execute("SELECT * FROM applications")
    records = cursor.fetchall()

    if not records:
        print("No applications found!")
        return

    for app in records:
        print("\nID:", app[0])
        print("Company:", app[1])
        print("Role:", app[2])
        print("Status:", app[3])
        print("------------------------")


def find_application():
    company = input("Enter company name: ").strip()
    role = input("Enter job role: ").strip()

    cursor.execute("""
        SELECT id FROM applications
        WHERE LOWER(company) = LOWER(?)
        AND LOWER(role) = LOWER(?)
    """, (company, role))

    return cursor.fetchone()


def update_application():
    print("\n--- UPDATE APPLICATION ---")

    record = find_application()

    if record is None:
        print("Application not found!")
        return

    print("1. Applied")
    print("2. Interview")
    print("3. Selected")
    print("4. Rejected")

    statuses = {
        "1": "Applied",
        "2": "Interview",
        "3": "Selected",
        "4": "Rejected"
    }

    choice = input("Choose new status: ")

    if choice not in statuses:
        print("Invalid status!")
        return

    cursor.execute("""
        UPDATE applications
        SET status = ?
        WHERE id = ?
    """, (statuses[choice], record[0]))

    connection.commit()
    print("Application updated successfully!")


def delete_application():
    print("\n--- DELETE APPLICATION ---")

    record = find_application()

    if record is None:
        print("Application not found!")
        return

    confirm = input("Are you sure? (yes/no): ")

    if confirm.lower() == "yes":
        cursor.execute(
            "DELETE FROM applications WHERE id = ?",
            (record[0],)
        )
        connection.commit()
        print("Application deleted successfully!")
    else:
        print("Deletion cancelled.")


# =====================================
# SKILLS MANAGEMENT
# =====================================

def add_skill():
    skill = input("Enter skill name: ").strip()

    if not skill:
        print("Skill name cannot be empty!")
        return

    try:
        current = int(input("Enter current level (1-5): "))
        target = int(input("Enter target level (1-5): "))

        if not (1 <= current <= 5 and 1 <= target <= 5):
            print("Levels must be between 1 and 5!")
            return

        if current > target:
            print("Current level cannot exceed target level!")
            return

        cursor.execute("""
            INSERT INTO skills
            (skill_name, current_level, target_level)
            VALUES (?, ?, ?)
        """, (skill, current, target))

        connection.commit()
        print("Skill added successfully!")

    except ValueError:
        print("Please enter valid numbers!")

    except sqlite3.IntegrityError:
        print("This skill already exists!")


def view_skills():
    cursor.execute("SELECT * FROM skills")
    records = cursor.fetchall()

    if not records:
        print("No skills added yet!")
        return

    print("\n========== YOUR SKILLS ==========")

    for skill in records:
        print("\nSkill:", skill[1])
        print("Current Level:", skill[2], "/5")
        print("Target Level:", skill[3], "/5")
        print("------------------------")


def update_skill():
    skill_name = input("Enter skill name to update: ").strip()

    cursor.execute("""
        SELECT id, current_level, target_level
        FROM skills
        WHERE LOWER(skill_name) = LOWER(?)
    """, (skill_name,))

    skill = cursor.fetchone()

    if skill is None:
        print("Skill not found!")
        return

    print("Current Level:", skill[1])
    print("Target Level:", skill[2])

    try:
        new_level = int(input("Enter new current level (1-5): "))

        if not 1 <= new_level <= 5:
            print("Level must be between 1 and 5!")
            return

        if new_level > skill[2]:
            print("New level cannot exceed your target level!")
            return

        cursor.execute("""
            UPDATE skills
            SET current_level = ?
            WHERE id = ?
        """, (new_level, skill[0]))

        connection.commit()
        print("Skill level updated successfully!")

    except ValueError:
        print("Please enter a valid number!")


def analyse_skills():
    cursor.execute("SELECT * FROM skills")
    records = cursor.fetchall()

    if not records:
        print("Add some skills first!")
        return

    print("\n========== SKILL ANALYSIS ==========")

    for skill in records:
        name = skill[1]
        current = skill[2]
        target = skill[3]
        gap = target - current

        print("\nSkill:", name)
        print("Current Level:", current)
        print("Target Level:", target)
        print("Skill Gap:", gap)

        if gap == 0:
            print("Result: Target achieved!")
        elif gap >= 3:
            print("Result: High improvement priority.")
        else:
            print("Result: Keep practising!")


# =====================================
# LEARNING TRACKER
# =====================================

def add_learning():
    print("\n========== ADD LEARNING ACTIVITY ==========")

    topic = input("Enter topic (Python/SQL/DSA etc.): ").strip()
    activity = input("What did you practise? ").strip()

    if not topic or not activity:
        print("Topic and activity cannot be empty!")
        return

    try:
        duration = int(input("Enter duration in minutes: "))

        if duration <= 0:
            print("Duration must be greater than zero!")
            return

        activity_date = input(
            "Enter date (YYYY-MM-DD) or press Enter for today: "
        ).strip()

        if activity_date == "":
            activity_date = date.today().isoformat()
        else:
            datetime.strptime(activity_date, "%Y-%m-%d")

        cursor.execute("""
            INSERT INTO learning
            (topic, activity, duration, activity_date)
            VALUES (?, ?, ?, ?)
        """, (topic, activity, duration, activity_date))

        connection.commit()
        print("Learning activity added successfully!")

    except ValueError:
        print("Enter a valid duration or date (YYYY-MM-DD)!")


def view_learning():
    cursor.execute("""
        SELECT * FROM learning
        ORDER BY activity_date DESC, id DESC
    """)

    records = cursor.fetchall()

    if not records:
        print("No learning activities found!")
        return

    print("\n========== LEARNING HISTORY ==========")

    for item in records:
        print("\nID:", item[0])
        print("Topic:", item[1])
        print("Activity:", item[2])
        print("Duration:", item[3], "minutes")
        print("Date:", item[4])
        print("------------------------")


def update_learning():
    view_learning()

    try:
        activity_id = int(input("\nEnter activity ID to update: "))

        cursor.execute("""
            SELECT * FROM learning WHERE id = ?
        """, (activity_id,))

        item = cursor.fetchone()

        if item is None:
            print("Learning activity not found!")
            return

        print("Press Enter to keep the existing value.")

        topic = input("New topic: ").strip()
        activity = input("New activity: ").strip()
        duration_text = input("New duration in minutes: ").strip()
        activity_date = input("New date (YYYY-MM-DD): ").strip()

        new_topic = topic if topic else item[1]
        new_activity = activity if activity else item[2]
        new_duration = item[3]
        new_date = activity_date if activity_date else item[4]

        if duration_text:
            new_duration = int(duration_text)

            if new_duration <= 0:
                print("Duration must be greater than zero!")
                return

        if activity_date:
            datetime.strptime(activity_date, "%Y-%m-%d")

        cursor.execute("""
            UPDATE learning
            SET topic = ?,
                activity = ?,
                duration = ?,
                activity_date = ?
            WHERE id = ?
        """, (
            new_topic,
            new_activity,
            new_duration,
            new_date,
            activity_id
        ))

        connection.commit()
        print("Learning activity updated successfully!")

    except ValueError:
        print("Please enter a valid ID, duration or date!")


def delete_learning():
    view_learning()

    try:
        activity_id = int(input("\nEnter activity ID to delete: "))

        cursor.execute("""
            SELECT id FROM learning WHERE id = ?
        """, (activity_id,))

        if cursor.fetchone() is None:
            print("Learning activity not found!")
            return

        confirm = input("Confirm deletion? (yes/no): ")

        if confirm.lower() == "yes":
            cursor.execute("""
                DELETE FROM learning WHERE id = ?
            """, (activity_id,))

            connection.commit()
            print("Learning activity deleted successfully!")
        else:
            print("Deletion cancelled.")

    except ValueError:
        print("Please enter a valid ID!")


def total_learning_hours():
    cursor.execute("""
        SELECT COALESCE(SUM(duration), 0) FROM learning
    """)

    result = cursor.fetchone()[0]

    hours = result // 60
    minutes = result % 60

    print("\n========== LEARNING SUMMARY ==========")
    print("Total learning time:", hours, "hours", minutes, "minutes")


def topic_progress():
    cursor.execute("""
        SELECT topic, SUM(duration), COUNT(*)
        FROM learning
        GROUP BY LOWER(topic)
        ORDER BY SUM(duration) DESC
    """)

    records = cursor.fetchall()

    if not records:
        print("No learning activities found!")
        return

    print("\n========== TOPIC-WISE PROGRESS ==========")

    for item in records:
        hours = item[1] // 60
        minutes = item[1] % 60

        print("\nTopic:", item[0])
        print("Total time:", hours, "hours", minutes, "minutes")
        print("Activities completed:", item[2])
        print("------------------------")


# =====================================
# DAY 5 - CAREER DASHBOARD
# =====================================

def dashboard():
    print("\n" + "=" * 42)
    print("          CAREER DASHBOARD")
    print("=" * 42)

    # Internship statistics
    cursor.execute("SELECT COUNT(*) FROM applications")
    total_applications = cursor.fetchone()[0]

    print("\n--- INTERNSHIP OVERVIEW ---")
    print("Total Applications:", total_applications)

    cursor.execute("""
        SELECT status, COUNT(*)
        FROM applications
        GROUP BY status
    """)

    statuses = cursor.fetchall()

    for status in ["Applied", "Interview", "Selected", "Rejected"]:
        count = 0

        for record in statuses:
            if record[0].lower() == status.lower():
                count = record[1]

        print(status + ":", count)

    # Skills statistics
    cursor.execute("SELECT COUNT(*) FROM skills")
    total_skills = cursor.fetchone()[0]

    print("\n--- SKILLS OVERVIEW ---")
    print("Total Skills Tracked:", total_skills)

    cursor.execute("""
        SELECT skill_name, current_level, target_level
        FROM skills
        ORDER BY (target_level - current_level) DESC
    """)

    skills = cursor.fetchall()

    if skills:
        for skill in skills:
            gap = skill[2] - skill[1]

            print("\nSkill:", skill[0])
            print("Current Level:", skill[1], "/5")
            print("Target Level:", skill[2], "/5")
            print("Improvement Gap:", gap)

    else:
        print("No skills added yet!")

    # Learning statistics
    cursor.execute("""
        SELECT COALESCE(SUM(duration), 0)
        FROM learning
    """)

    total_minutes = cursor.fetchone()[0]

    print("\n--- LEARNING OVERVIEW ---")
    print(
        "Total Learning Time:",
        total_minutes // 60,
        "hours",
        total_minutes % 60,
        "minutes"
    )

    cursor.execute("""
        SELECT topic, SUM(duration), COUNT(*)
        FROM learning
        GROUP BY LOWER(topic)
        ORDER BY SUM(duration) DESC
        LIMIT 1
    """)

    most_practised = cursor.fetchone()

    if most_practised:
        print("Most Practised Topic:", most_practised[0])
        print("Time Spent:", most_practised[1], "minutes")
        print("Activities:", most_practised[2])
    else:
        print("Most Practised Topic: No records yet")

    print("\n" + "=" * 42)
    print("       END OF CAREER DASHBOARD")
    print("=" * 42)


# =====================================
# MAIN MENU
# =====================================

while True:
    print("\n================================")
    print("     My Next Chapter")
    print("================================")

    print("\n--- INTERNSHIP MANAGEMENT ---")
    print("1. Add Internship")
    print("2. View Applications")
    print("3. Update Application")
    print("4. Exit")
    print("5. Delete Application")

    print("\n--- SKILLS MANAGEMENT ---")
    print("6. Add Skill")
    print("7. View Skills")
    print("8. Analyse Skills")
    print("9. Update Skill Level")

    print("\n--- LEARNING TRACKER ---")
    print("10. Add Learning Activity")
    print("11. View Learning History")
    print("12. Update Learning Activity")
    print("13. Delete Learning Activity")
    print("14. Total Learning Hours")
    print("15. Topic-wise Progress")

    print("\n--- CAREER DASHBOARD ---")
    print("16. View Career Dashboard")

    print("--------------------------------")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_application()

    elif choice == "2":
        view_applications()

    elif choice == "3":
        update_application()

    elif choice == "4":
        print("Thank you for using My Next Chapter!")
        break

    elif choice == "5":
        delete_application()

    elif choice == "6":
        add_skill()

    elif choice == "7":
        view_skills()

    elif choice == "8":
        analyse_skills()

    elif choice == "9":
        update_skill()

    elif choice == "10":
        add_learning()

    elif choice == "11":
        view_learning()

    elif choice == "12":
        update_learning()

    elif choice == "13":
        delete_learning()

    elif choice == "14":
        total_learning_hours()

    elif choice == "15":
        topic_progress()

    elif choice == "16":
        dashboard()

    else:
        print("Invalid choice! Please select 1 to 16.")


# =====================================
# CLOSE DATABASE
# =====================================

connection.close()

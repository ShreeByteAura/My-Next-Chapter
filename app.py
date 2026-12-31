import sqlite3
import streamlit as st
from datetime import date

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="My Next Chapter",
    page_icon="next_chapter_icon.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_NAME = "career_companion.db"

# ==========================================
# DATABASE CONNECTION
# ==========================================

connection = sqlite3.connect(DB_NAME)
cursor = connection.cursor()
# CREATE DATABASE TABLES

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
    current_level INTEGER,
    target_level INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS learning (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    activity TEXT NOT NULL,
    duration INTEGER,
    activity_date TEXT
)
""")

connection.commit()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_application_records():
    cursor.execute("""
        SELECT id, company, role, status
        FROM applications
        ORDER BY id DESC
    """)
    return cursor.fetchall()


def get_skill_records():
    cursor.execute("""
        SELECT id, skill_name, current_level, target_level
        FROM skills
        ORDER BY id
    """)
    return cursor.fetchall()


def get_learning_records():
    cursor.execute("""
        SELECT id, topic, activity, duration, activity_date
        FROM learning
        ORDER BY activity_date DESC, id DESC
    """)
    return cursor.fetchall()


def show_status_chart():
    statuses = ["Applied", "Interview", "Selected", "Rejected"]

    cursor.execute("""
        SELECT LOWER(status), COUNT(*)
        FROM applications
        GROUP BY LOWER(status)
    """)

    records = cursor.fetchall()
    status_counts = dict(records)
    total = sum(status_counts.values())

    if total == 0:
        st.info("No internship applications recorded yet.")
        return

    for status in statuses:
        count = status_counts.get(status.lower(), 0)

        st.write(f"**{status} — {count}**")
        st.progress(count / total)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("My Next Chapter")
st.sidebar.caption("Your career journey, one step at a time.")

page = st.sidebar.radio(
    "Navigate",
    [
        "Dashboard",
        "Internship Manager",
        "Skills Tracker",
        "Learning Tracker",
        "Analytics"
    ]
)

st.sidebar.divider()
st.sidebar.info("Learn • Track • Improve")


# ==========================================
# 1. DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("My Next Chapter")
    st.write("Your career journey, one step at a time.")

    cursor.execute("SELECT COUNT(*) FROM applications")
    total_applications = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM skills")
    total_skills = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(duration), 0)
        FROM learning
    """)
    total_minutes = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM applications
        WHERE LOWER(status) = 'selected'
    """)
    selected = cursor.fetchone()[0]

    st.divider()
    st.subheader("Career Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Applications", total_applications)
    col2.metric("Skills Tracked", total_skills)
    col3.metric("Learning Hours", round(total_minutes / 60, 2))
    col4.metric("Selected", selected)

    st.divider()
    st.subheader("Internship Status")

    show_status_chart()

    st.divider()
    st.subheader("Skill Improvement")

    skills = get_skill_records()

    if skills:
        for skill in skills:
            skill_id, name, current, target = skill
            gap = target - current

            st.write(f"**{name}**")
            st.caption(
                f"Current Level: {current}/5 | Target Level: {target}/5"
            )

            st.progress(current / 5)

            if gap == 0:
                st.success("Target achieved!")
            else:
                st.caption(f"Improvement gap: {gap}")

    else:
        st.info("Add skills to monitor your progress.")

    st.divider()
    st.subheader("Learning Summary")

    if total_minutes > 0:
        st.success(
            f"You have recorded {total_minutes // 60} hours "
            f"and {total_minutes % 60} minutes of learning."
        )
    else:
        st.info("Start recording your learning activities.")


# ==========================================
# 2. INTERNSHIP MANAGER
# ==========================================

elif page == "Internship Manager":

    st.title("Internship Manager")
    st.write("Manage all your internship applications.")

    tab1, tab2, tab3 = st.tabs([
        "Add Application",
        "View Applications",
        "Update / Delete"
    ])

    # ADD APPLICATION

    with tab1:

        with st.form("add_application_form", clear_on_submit=True):

            company = st.text_input("Company Name")
            role = st.text_input("Job Role")

            submitted = st.form_submit_button("Add Application")

            if submitted:

                if not company.strip() or not role.strip():
                    st.error("Please enter company and job role.")

                else:
                    cursor.execute("""
                        SELECT id FROM applications
                        WHERE LOWER(company) = LOWER(?)
                        AND LOWER(role) = LOWER(?)
                    """, (company.strip(), role.strip()))

                    if cursor.fetchone():
                        st.warning("This application already exists.")

                    else:
                        cursor.execute("""
                            INSERT INTO applications
                            (company, role, status)
                            VALUES (?, ?, ?)
                        """, (
                            company.strip(),
                            role.strip(),
                            "Applied"
                        ))

                        connection.commit()
                        st.success("Application added successfully!")

    # VIEW APPLICATIONS

    with tab2:

        records = get_application_records()

        if records:

            for app in records:

                with st.container(border=True):
                    st.write(f"**{app[1]}**")
                    st.write("Role:", app[2])
                    st.write("Status:", app[3])
                    st.caption(f"Application ID: {app[0]}")

        else:
            st.info("No applications found.")

    # UPDATE / DELETE

    if st.session_state.get("update_success"):
         st.success("Application updated successfully!")
    st.session_state["update_success"] = False
    if st.session_state.get("delete_success"):
         st.success("Application deleted successfully!")
    st.session_state["delete_success"] = False
    with tab3:

        records = get_application_records()

        if records:

            app_options = {
                f"{app[1]} - {app[2]} (ID: {app[0]})": app
                for app in records
            }

            selected_app = st.selectbox(
                "Select application",
                list(app_options.keys()),
                key="application_select"
            )

            app = app_options[selected_app]
            app_id = app[0]

            statuses = [
                "Applied",
                "Interview",
                "Selected",
                "Rejected"
            ]

            with st.form("update_application_form"):

                new_status = st.selectbox(
                    "Choose new status",
                    statuses,
                    index=statuses.index(app[3])
                    if app[3] in statuses else 0
                )

                update = st.form_submit_button("Update Status")

                if update:

                    cursor.execute("""
                        UPDATE applications
                        SET status = ?
                        WHERE id = ?
                    """, (new_status, app_id))

                    connection.commit()
                    st.session_state["update_success"] = True
                    st.rerun()

            with st.form("delete_application_form"):

                confirm = st.checkbox(
                    "I confirm that I want to delete this application."
                )

                delete = st.form_submit_button("Delete Application")

                if delete:

                    if confirm:

                        cursor.execute("""
                            DELETE FROM applications
                            WHERE id = ?
                        """, (app_id,))

                        connection.commit()
                        st.session_state["delete_success"] = True
                        st.rerun()
                        
                        

                    else:
                        st.error("Please confirm before deleting.")

        else:
            st.info("No applications available.")


# ==========================================
# 3. SKILLS TRACKER
# ==========================================

elif page == "Skills Tracker":

    st.title("Skills Tracker")
    st.write("Track your technical skills and improvement goals.")

    tab1, tab2, tab3 = st.tabs([
        "Add Skill",
        "View Skills",
        "Update Skill"
    ])

    # ADD SKILL

    with tab1:

        with st.form("add_skill_form", clear_on_submit=True):

            skill_name = st.text_input("Skill Name")

            current_level = st.selectbox(
                "Current Level",
                options=[1, 2, 3, 4, 5],
                format_func=lambda x: f"Level {x}"
            )

            target_level = st.selectbox(
                "Target Level",
                options=[1, 2, 3, 4, 5],
                index=4,
                format_func=lambda x: f"Level {x}"
            )

            submitted = st.form_submit_button("Add Skill")

            if submitted:

                if not skill_name.strip():
                    st.error("Please enter a skill name.")

                elif current_level > target_level:
                    st.error(
                        "Current level cannot exceed target level."
                    )

                else:

                    try:
                        cursor.execute("""
                            INSERT INTO skills
                            (skill_name, current_level, target_level)
                            VALUES (?, ?, ?)
                        """, (
                            skill_name.strip(),
                            current_level,
                            target_level
                        ))

                        connection.commit()
                        st.success("Skill added successfully!")

                    except sqlite3.IntegrityError:
                        st.warning("This skill already exists.")

    # VIEW SKILLS

    with tab2:

        skills = get_skill_records()

        if skills:

            for skill in skills:

                with st.container(border=True):

                    st.subheader(skill[1])
                    st.progress(skill[2] / 5)

                    st.write(f"Current Level: {skill[2]}/5")
                    st.write(f"Target Level: {skill[3]}/5")

                    gap = skill[3] - skill[2]

                    st.write(f"Improvement Gap: {gap}")

                    if gap == 0:
                        st.success("Target achieved!")
                    else:
                        st.info("Keep practising!")

        else:
            st.info("No skills added yet.")

    # UPDATE SKILL

    if st.session_state.get("skill_update_success"):
        st.success("Skill updated successfully!")
    st.session_state["skill_update_success"] = False
    with tab3:

        skills = get_skill_records()

        if skills:

            skill_options = {
                skill[1]: skill
                for skill in skills
            }

            selected_skill = st.selectbox(
                "Select skill",
                list(skill_options.keys()),
                key="skill_select"
            )

            skill = skill_options[selected_skill]

            skill_id = skill[0]
            current = skill[2]
            target = skill[3]

            with st.form("update_skill_form"):

                st.write("Current Level:", current)
                st.write("Target Level:", target)

                new_level = st.selectbox(
                    "Choose Current Level",
                    options=list(range(1, target + 1)),
                    index=current - 1,
                    format_func=lambda x: f"Level {x}"
                )

                update = st.form_submit_button("Update Skill")

                if update:

                    cursor.execute("""
                        UPDATE skills
                        SET current_level = ?
                        WHERE id = ?
                    """, (new_level, skill_id))

                    connection.commit()
                    st.session_state["skill_update_success"] = True
                    st.rerun()
                    

        else:
            st.info("Add a skill before updating it.")


# ==========================================
# 4. LEARNING TRACKER
# ==========================================

elif page == "Learning Tracker":

    st.title("Learning Tracker")
    st.write("Record and manage your daily learning.")

    tab1, tab2, tab3 = st.tabs([
        "Add Activity",
        "View History",
        "Update / Delete"
    ])

    # ADD ACTIVITY

    with tab1:

        with st.form("learning_form", clear_on_submit=True):

            topic = st.text_input("Topic")
            activity = st.text_area("What did you practise?")

            duration = st.number_input(
                "Duration in minutes",
                min_value=1,
                value=30
            )

            activity_date = st.date_input(
                "Learning Date",
                value=date.today()
            )

            submitted = st.form_submit_button("Save Activity")

            if submitted:

                if not topic.strip() or not activity.strip():
                    st.error("Please enter topic and activity.")

                else:

                    cursor.execute("""
                        INSERT INTO learning
                        (topic, activity, duration, activity_date)
                        VALUES (?, ?, ?, ?)
                    """, (
                        topic.strip(),
                        activity.strip(),
                        duration,
                        activity_date.isoformat()
                    ))

                    connection.commit()
                    st.success("Learning activity saved!")

    # VIEW HISTORY

    with tab2:

        records = get_learning_records()

        if records:

            for item in records:

                with st.container(border=True):

                    st.subheader(item[1])
                    st.write("Activity:", item[2])
                    st.write("Duration:", item[3], "minutes")
                    st.write("Date:", item[4])
                    st.caption(f"Activity ID: {item[0]}")

        else:
            st.info("No learning activities found.")

    # UPDATE / DELETE
    if st.session_state.get("learning_update_success"):
        st.success("Learning activity updated successfully!")
    st.session_state["learning_update_success"] = False
    with tab3:

        records = get_learning_records()

        if records:

            learning_options = {
                f"{item[1]} - {item[2]} (ID: {item[0]})": item
                for item in records
            }

            selected_activity = st.selectbox(
                "Select learning activity",
                list(learning_options.keys()),
                key="learning_select"
            )

            item = learning_options[selected_activity]
            activity_id = item[0]

            with st.form("update_learning_form"):

                new_topic = st.text_input(
                    "Topic",
                    value=item[1]
                )

                new_activity = st.text_area(
                    "Activity",
                    value=item[2]
                )

                new_duration = st.number_input(
                    "Duration in minutes",
                    min_value=1,
                    value=max(1, item[3])
                )

                new_date = st.date_input(
                    "Activity Date",
                    value=date.fromisoformat(item[4])
                )

                update = st.form_submit_button("Update Activity")

                if update:

                    if not new_topic.strip() or not new_activity.strip():
                        st.error("Topic and activity cannot be empty.")

                    else:

                        cursor.execute("""
                            UPDATE learning
                            SET topic = ?,
                                activity = ?,
                                duration = ?,
                                activity_date = ?
                            WHERE id = ?
                        """, (
                            new_topic.strip(),
                            new_activity.strip(),
                            new_duration,
                            new_date.isoformat(),
                            activity_id
                        ))

                        connection.commit()
                        st.session_state["learning_update_success"] = True
                        st.rerun()
                        
                        
            if st.session_state.get("learning_delete_success"):
                st.success("Learning activity deleted successfully!")
            st.session_state["learning_delete_success"] = False
            with st.form("delete_learning_form"):

                confirm = st.checkbox(
                    "I confirm that I want to delete this activity."
                )

                delete = st.form_submit_button("Delete Activity")

                if delete:

                    if confirm:

                        cursor.execute("""
                            DELETE FROM learning
                            WHERE id = ?
                        """, (activity_id,))

                        connection.commit()
                        st.session_state["learning_delete_success"] = True
                        st.rerun()
                        
                        

                    else:
                        st.error("Please confirm before deleting.")

        else:
            st.info("No learning activities available.")


# ==========================================
# 5. ANALYTICS
# ==========================================

elif page == "Analytics":

    st.title("Career Analytics")
    st.write("Analyse your internship, skills and learning progress.")

    # INTERNSHIP ANALYSIS

    st.subheader("Internship Analysis")
    show_status_chart()

    st.divider()

    # LEARNING ANALYSIS

    st.subheader("Learning Analysis")

    cursor.execute("""
        SELECT MIN(topic), SUM(duration), COUNT(*)
        FROM learning
        GROUP BY LOWER(topic)
        ORDER BY SUM(duration) DESC
    """)

    learning_records = cursor.fetchall()

    if learning_records:

        total_learning = sum(item[1] for item in learning_records)

        for item in learning_records:

            topic = item[0]
            minutes = item[1]
            activities = item[2]

            st.write(f"**{topic}**")
            st.write(
                f"{minutes} minutes ({activities} activities)"
            )

            if total_learning > 0:
                st.progress(minutes / total_learning)

    else:
        st.info("No learning data available.")

    st.divider()

    # SKILL ANALYSIS

    st.subheader("Skill Improvement Analysis")

    skills = get_skill_records()

    if skills:

        for skill in skills:

            name = skill[1]
            current = skill[2]
            target = skill[3]

            st.write(f"**{name}**")
            st.write(
                f"Current: {current}/5 | "
                f"Target: {target}/5"
            )

            st.progress(current / 5)

    else:
        st.info("No skill data available.")


# ==========================================
# FOOTER
# ==========================================

st.sidebar.divider()
st.sidebar.caption("My Next Chapter")
st.sidebar.caption("Python + SQLite + Streamlit")

connection.close()

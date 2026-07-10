import sqlite3
import os
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schema.sql')

def init_db():
    print("Initializing SQLite Database...")
    if not os.path.exists(SCHEMA_PATH):
        print(f"Error: schema.sql not found at {SCHEMA_PATH}")
        return

    conn = sqlite3.connect(DATABASE_PATH)
    try:
        # Read and execute schema
        with open(SCHEMA_PATH, 'r') as f:
            schema_sql = f.read()
        conn.executescript(schema_sql)
        print("Database schema loaded successfully.")

        # Seed data
        cursor = conn.cursor()

        # 1. Create Users
        # Admin User
        admin_pass = generate_password_hash('admin123')
        cursor.execute("INSERT INTO users (username, password_hash, role, email) VALUES (?, ?, ?, ?)",
                       ('admin', admin_pass, 'admin', 'adrian.vance@physics.edu'))
        admin_user_id = cursor.lastrowid

        # Student Users
        student1_pass = generate_password_hash('student123')
        student2_pass = generate_password_hash('student123')
        student3_pass = generate_password_hash('student123')
        student4_pass = generate_password_hash('student123')
        student5_pass = generate_password_hash('student123')

        cursor.execute("INSERT INTO users (username, password_hash, role, email) VALUES (?, ?, ?, ?)",
                       ('alice', student1_pass, 'student', 'alice.smith@student.edu'))
        u1_id = cursor.lastrowid
        cursor.execute("INSERT INTO users (username, password_hash, role, email) VALUES (?, ?, ?, ?)",
                       ('bob', student2_pass, 'student', 'bob.jones@student.edu'))
        u2_id = cursor.lastrowid
        cursor.execute("INSERT INTO users (username, password_hash, role, email) VALUES (?, ?, ?, ?)",
                       ('charlie', student3_pass, 'student', 'charlie.brown@student.edu'))
        u3_id = cursor.lastrowid
        cursor.execute("INSERT INTO users (username, password_hash, role, email) VALUES (?, ?, ?, ?)",
                       ('diana', student4_pass, 'student', 'diana.prince@student.edu'))
        u4_id = cursor.lastrowid
        cursor.execute("INSERT INTO users (username, password_hash, role, email) VALUES (?, ?, ?, ?)",
                       ('ethan', student5_pass, 'student', 'ethan.hunt@student.edu'))
        u5_id = cursor.lastrowid

        # 2. Seed Professor Info
        cursor.execute("""
            INSERT INTO professors (name, designation, department, bio, research_interests, email, office_hours, image_url, google_scholar, orcid)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            'Dr. Adrian Vance',
            'Professor of Advanced Gravitational Physics',
            'Department of Theoretical Physics',
            'Dr. Adrian Vance has spent over 25 years researching gravitational anomalies, vacuum energy, and spacetime engineering. He holds a PhD in Quantum Cosmology from MIT and previously worked at the Breakthrough Propulsion Physics project. His groundbreaking work on Casimir cavity field density modulation is the cornerstone of modern antigravity research.',
            'Spacetime Engineering, Casimir Effect, Negative Mass Matter, Quantum Vacuum Fluctuations, Propulsion Systems',
            'adrian.vance@physics.edu',
            'Tuesdays & Thursdays, 2:00 PM - 4:00 PM, Room 402, Science Block B',
            'prof_vance.jpg',
            'https://scholar.google.com/citations?user=ExampleVance',
            'https://orcid.org/0000-0002-1825-0097'
        ))

        # 3. Seed Students
        cursor.execute("""
            INSERT INTO students (user_id, name, roll_number, enrollment_number, email, phone, department, semester, photograph, attendance_percentage)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (u1_id, 'Alice Smith', 'AG-2026-001', 'EN-88129', 'alice.smith@student.edu', '+1 (555) 019-2831', 'Theoretical Physics', 4, 'alice.jpg', 95.0))
        s1_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO students (user_id, name, roll_number, enrollment_number, email, phone, department, semester, photograph, attendance_percentage)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (u2_id, 'Bob Jones', 'AG-2026-002', 'EN-88130', 'bob.jones@student.edu', '+1 (555) 019-2832', 'Theoretical Physics', 4, 'bob.jpg', 88.5))
        s2_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO students (user_id, name, roll_number, enrollment_number, email, phone, department, semester, photograph, attendance_percentage)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (u3_id, 'Charlie Brown', 'AG-2026-003', 'EN-88131', 'charlie.brown@student.edu', '+1 (555) 019-2833', 'Aerospace Engineering', 4, 'charlie.jpg', 72.0))
        s3_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO students (user_id, name, roll_number, enrollment_number, email, phone, department, semester, photograph, attendance_percentage)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (u4_id, 'Diana Prince', 'AG-2026-004', 'EN-88132', 'diana.prince@student.edu', '+1 (555) 019-2834', 'Theoretical Physics', 4, 'diana.jpg', 100.0))
        s4_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO students (user_id, name, roll_number, enrollment_number, email, phone, department, semester, photograph, attendance_percentage)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (u5_id, 'Ethan Hunt', 'AG-2026-005', 'EN-88133', 'ethan.hunt@student.edu', '+1 (555) 019-2835', 'Applied Physics', 4, 'ethan.jpg', 91.2))
        s5_id = cursor.lastrowid

        # 4. Seed Course Notes (Modules 1, 2, 3)
        cursor.execute("""
            INSERT INTO course_notes (title, module_number, description, pdf_path, ppt_path, video_url)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            'Introduction to Gravitational Fields & Historical Milestones',
            1,
            'This module covers Newton’s Universal Gravitation, Einstein’s general relativity basics, and early attempts at gravity modification (e.g., Biefeld-Brown effect, Podkletnov rotating superconductor experiments).',
            'Module_1_Introduction.pdf',
            'Module_1_Introduction.pptx',
            'https://www.youtube.com/embed/dQw4w9WgXcQ'
        ))

        cursor.execute("""
            INSERT INTO course_notes (title, module_number, description, pdf_path, ppt_path, video_url)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            'Negative Mass and Spacetime Metric Engineering',
            2,
            'Mathematical treatment of negative mass matter, Alcubierre metric formulation, Casimir effect and negative energy density requirements for spacetime warping.',
            'Module_2_Physics_Concepts.pdf',
            'Module_2_Physics_Concepts.pptx',
            'https://www.youtube.com/embed/dQw4w9WgXcQ'
        ))

        cursor.execute("""
            INSERT INTO course_notes (title, module_number, description, pdf_path, ppt_path, video_url)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            'Superconductors, Casimir Cavities and Experimental Apparatus',
            3,
            'A review of modern experimental setups: rotating superconducting disks, high-voltage asymmetric capacitors, Casimir cavity resonance, and laser interferometry for detecting local metric deviations.',
            'Module_3_Experimental_Methods.pdf',
            'Module_3_Experimental_Methods.pptx',
            'https://www.youtube.com/embed/dQw4w9WgXcQ'
        ))

        # 5. Seed Assignments
        due_date_1 = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
        due_date_2 = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
        
        cursor.execute("""
            INSERT INTO assignments (title, description, due_date, pdf_path, max_marks)
            VALUES (?, ?, ?, ?, ?)
        """, (
            'Assignment 1: Gravitational Stress Tensor Derivation',
            'Derive the components of the stress-energy tensor required to generate a localized gravitational repulsive force field. Include assumptions regarding exotic matter density.',
            due_date_1,
            'Assignment_1_Stress_Tensor.pdf',
            100
        ))
        a1_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO assignments (title, description, due_date, pdf_path, max_marks)
            VALUES (?, ?, ?, ?, ?)
        """, (
            'Assignment 2: Casimir Cavity Design Proposal',
            'Draft a technical proposal for a micro-fabricated Casimir cavity array configured to produce a measurable negative energy density. Highlight sensor calibration methods.',
            due_date_2,
            'Assignment_2_Casimir_Design.pdf',
            100
        ))
        a2_id = cursor.lastrowid

        # 6. Seed Submissions
        cursor.execute("""
            INSERT INTO submissions (assignment_id, student_id, file_path, submission_date, status, marks, feedback)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            a1_id,
            s1_id,
            'alice_submission_a1.pdf',
            (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'),
            'graded',
            95,
            'Excellent mathematical rigor! The derivation of the negative energy envelope was highly detailed and accurate.'
        ))

        cursor.execute("""
            INSERT INTO submissions (assignment_id, student_id, file_path, submission_date, status, marks, feedback)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            a1_id,
            s2_id,
            'bob_submission_a1.pdf',
            (datetime.now() - timedelta(hours=4)).strftime('%Y-%m-%d %H:%M:%S'),
            'submitted',
            None,
            None
        ))

        # 7. Seed Announcements
        cursor.execute("""
            INSERT INTO announcements (title, content, created_at)
            VALUES (?, ?, ?)
        """, (
            'Welcome to the Theoretical Antigravity Course!',
            'Welcome, students! This semester we will delve into gravity modification theories and experimental methods. Make sure to download the syllabus and read Module 1 notes before our next class.',
            (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S')
        ))

        cursor.execute("""
            INSERT INTO announcements (title, content, created_at)
            VALUES (?, ?, ?)
        """, (
            'Midterm Exam Announcement',
            'The midterm exam is scheduled for two weeks from today. It will cover Modules 1 & 2. Please review your lecture notes and verify that you can access the reference PDFs.',
            (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S')
        ))

        # 8. Seed Attendance Logs
        # Seed attendance for past 5 days
        for day in range(5):
            log_date = (datetime.now() - timedelta(days=day)).strftime('%Y-%m-%d')
            # Student 1 (Alice): Present on all
            cursor.execute("INSERT OR IGNORE INTO attendance_logs (student_id, date, status) VALUES (?, ?, ?)", (s1_id, log_date, 'Present'))
            # Student 2 (Bob): Present on all except day 2
            status = 'Absent' if day == 2 else 'Present'
            cursor.execute("INSERT OR IGNORE INTO attendance_logs (student_id, date, status) VALUES (?, ?, ?)", (s2_id, log_date, status))
            # Student 3 (Charlie): Absent on day 1, 3
            status = 'Absent' if day in (1, 3) else 'Present'
            cursor.execute("INSERT OR IGNORE INTO attendance_logs (student_id, date, status) VALUES (?, ?, ?)", (s3_id, log_date, status))
            # Student 4 (Diana): Present on all
            cursor.execute("INSERT OR IGNORE INTO attendance_logs (student_id, date, status) VALUES (?, ?, ?)", (s4_id, log_date, 'Present'))
            # Student 5 (Ethan): Present on all except day 4
            status = 'Absent' if day == 4 else 'Present'
            cursor.execute("INSERT OR IGNORE INTO attendance_logs (student_id, date, status) VALUES (?, ?, ?)", (s5_id, log_date, status))

        # 9. Seed activity logs
        cursor.execute("INSERT INTO activity_logs (user_id, action) VALUES (?, ?)", (admin_user_id, 'Database initialized and seeded.'))

        conn.commit()
        print("Database initialized and seeded successfully!")

    except Exception as e:
        conn.rollback()
        print(f"Error seeding database: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    init_db()

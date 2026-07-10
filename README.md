# Antigravity Course Portal

A modern, responsive, and professional academic course portal for a specialized course on **Antigravity and Spacetime Engineering**. Built using a Python Flask backend, an SQLite database for secure data persistence, and HTML5, CSS3, and JavaScript on the frontend. The interface employs a premium glassmorphic dark-mode default theme with a dark/light mode toggle, dynamic Chart.js analytics, and mobile-friendly responsive grid systems.

---

## 🌟 Key Features

### 1. Unified Dashboard
- **Administrator Dashboard**: Displays total student stats, total notes released, average class attendance metrics, ungraded submissions count, dynamic Chart.js charts (for attendance and grade distributions), recent submissions activity logs, and a database backup trigger.
- **Student Dashboard**: Displays individual attendance %, assignment completion tracker, average grade score, and Chart.js graphs tracking their marks history compared against the class average. Allows students to dynamically update their contact info.

### 2. Lecture & Course Notes
- Structured by Modules (Module 1: Introduction, Module 2: Physics Concepts, Module 3: Experimental Methods).
- Downloadable PDF and PowerPoint slides.
- Embedded video lectures with dynamic video players.
- Client-side search and module filtering.
- Admin portal to publish new slides, descriptions, and video links (with automatic file upload security).

### 3. Assignments Portal
- Detailed assignment descriptions, due dates, and instruction downloads.
- Role-based tabs (for Admins to review and download all student PDF submissions, grade them, and enter feedback).
- Student submission cards allowing PDF uploads, displaying status (Not Submitted, Awaiting Grading, or Graded), and showing marked scores and comments.

### 4. Secure Student Management (CRUD)
- Complete CRUD system for student records (Add Student, Edit Student, Delete Student).
- Administrative actions automatically manage both the student record and login accounts.
- Filter by department and semester with real-time text-search.
- Export student data to CSV.

### 5. Authentication & Audit Trail
- Safe session-based login with hashed password storage using `pbkdf2:sha256` via `werkzeug.security`.
- Strict decorators checking role privileges (Admin vs Student).
- Automatic logging of critical user activities (e.g., logins, database resets, notes uploads, submissions, and grading actions) in the `activity_logs` table.

---

## 🛠️ Tech Stack
- **Backend**: Python (Flask)
- **Database**: SQLite3
- **Frontend CSS**: Custom Vanilla CSS (with glassmorphism layers, HSL variables, and fluid typography)
- **Frontend JS**: Vanilla JavaScript (theme toggler, mobile drawer menu, and alert dismissals)
- **Icons**: Font Awesome (CDN)
- **Visual Analytics**: Chart.js (CDN)

---

## 📁 Project Structure

```
my-website/
├── app.py                      # Core Flask router and controllers
├── database.py                 # SQLite database query wrappers
├── schema.sql                  # Database table definitions
├── init_db.py                  # Database initialization and seeder
├── requirements.txt            # Python dependencies list
├── verify_routes.py            # Unit testing script
├── README.md                   # Setup documentation
├── static/
│   ├── css/
│   │   └── style.css           # Custom styling and animations
│   ├── js/
│   │   ├── main.js             # General page scripts and alerts
│   │   └── dashboard.js        # Chart.js initialization
│   ├── uploads/                # Dynamic file uploads directory
│   │   ├── prof_vance.jpg      # Professor image (AI Generated)
│   │   ├── notes/              # Uploaded PDF/PPT files
│   │   └── submissions/        # Uploaded Student PDF submissions
│   └── syllabus_physics402.pdf # Downloadable syllabus file
└── templates/                  # Jinja2 Layout Templates
    ├── base.html               # Main website layout shell
    ├── index.html              # Home page and Announcements
    ├── professor.html          # Professor Biography
    ├── notes.html              # Course materials and uploads
    ├── assignments.html        # Submissions and grading panel
    ├── students.html           # Student database CRUD
    ├── dashboard.html          # Dynamic dashboards switcher
    ├── contact.html            # Forms and Maps integration
    └── login.html              # Secure Login screen
```

---

## 🚀 Installation & Local Running

### Prerequisites
- Python 3.10 or 3.11 installed.

### 1. Clone/Navigate to folder
Ensure you are in the project folder:
```bash
cd "c:\Users\DELL\Documents\My website"
```

### 2. Install Packages
Using pip to install Flask:
```bash
pip install -r requirements.txt
```

### 3. Initialize & Seed Database
Run the seeder script. This loads the schema and seeds default data (like notes, test students, assignments, and grades):
```bash
python init_db.py
```

### 4. Start the Application
Launch the Flask development server:
```bash
python app.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000/`**

---

## 🔑 Seeded Demo Credentials

| Role | Username | Password | Purpose |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin123` | Upload notes, grade submissions, CRUD students, download DB backup. |
| **Student** | `alice` | `student123` | View notes, download slides, submit assignments, track personal progress. |

---

## 🧪 Running Unit Tests
We have built unit tests utilizing Flask's test client to check router status codes. Run it via:
```bash
python verify_routes.py
```
You should see:
```text
Ran 7 tests in 0.707s
OK
```

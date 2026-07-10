import os
import shutil
import csv
import io
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory, Response
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime

# Import Database operations
from database import query_db, execute_db, get_db_connection

app = Flask(__name__)
app.secret_key = 'antigravity_secret_key_2026'

# Configure upload folders
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_NOTES_DIR = os.path.join(BASE_DIR, 'static', 'uploads', 'notes')
UPLOAD_SUBMISSIONS_DIR = os.path.join(BASE_DIR, 'static', 'uploads', 'submissions')
UPLOAD_BASE_DIR = os.path.join(BASE_DIR, 'static', 'uploads')

for directory in [UPLOAD_NOTES_DIR, UPLOAD_SUBMISSIONS_DIR, UPLOAD_BASE_DIR]:
    os.makedirs(directory, exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'ppt', 'pptx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ==================== AUDIT LOGS HELPER ====================
def log_activity(user_id, action):
    execute_db("INSERT INTO activity_logs (user_id, action) VALUES (?, ?)", (user_id, action))

# ==================== CONTEXT PROCESSORS ====================
@app.context_processor
def inject_active_page():
    # Helper to highlight active menu item in navbar
    return dict(active_page=request.endpoint)

# ==================== ROUTE DECORATORS ====================
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(role):
    def decorator(f):
        from functools import wraps
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session or session.get('role') != role:
                flash('Unauthorized access.', 'danger')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ==================== CORE VIEWS ====================

@app.route('/')
def index():
    announcements = query_db("SELECT * FROM announcements ORDER BY created_at DESC")
    return render_template('index.html', announcements=announcements)

@app.route('/professor')
def professor():
    prof = query_db("SELECT * FROM professors LIMIT 1", one=True)
    if not prof:
        # Fallback empty profile
        prof = {
            'name': 'Dr. Adrian Vance', 'designation': 'Faculty', 'department': 'Physics',
            'bio': '', 'research_interests': '', 'email': '', 'office_hours': '',
            'image_url': 'prof_vance.jpg', 'google_scholar': '#', 'orcid': '#'
        }
    return render_template('professor.html', prof=prof)

@app.route('/notes')
def notes():
    notes_list = query_db("SELECT * FROM course_notes ORDER BY module_number ASC, created_at DESC")
    return render_template('notes.html', notes=notes_list)

@app.route('/assignments')
def assignments():
    role = session.get('role')
    user_id = session.get('user_id')
    
    if role == 'student':
        # Get student ID
        student = query_db("SELECT id FROM students WHERE user_id = ?", (user_id,), one=True)
        if student:
            # Query all assignments and join with student submission if it exists
            assignments_list = query_db("""
                SELECT a.*, s.status as sub_status, s.marks as sub_marks, 
                       s.feedback as sub_feedback, s.submission_date as sub_date, s.file_path as sub_file
                FROM assignments a
                LEFT JOIN submissions s ON a.id = s.assignment_id AND s.student_id = ?
                ORDER BY a.due_date ASC
            """, (student['id'],))
        else:
            assignments_list = []
        return render_template('assignments.html', assignments=assignments_list)
        
    elif role == 'admin':
        # Admin gets all assignments and all submissions
        assignments_list = query_db("SELECT * FROM assignments ORDER BY due_date ASC")
        submissions = query_db("""
            SELECT s.*, st.name as student_name, st.roll_number, a.title as assignment_title
            FROM submissions s
            JOIN students st ON s.student_id = st.id
            JOIN assignments a ON s.assignment_id = a.id
            ORDER BY s.submission_date DESC
        """)
        return render_template('assignments.html', assignments=assignments_list, submissions=submissions)
        
    else:
        # Guest views standard tasks
        assignments_list = query_db("SELECT * FROM assignments ORDER BY due_date ASC")
        return render_template('assignments.html', assignments=assignments_list)

@app.route('/students')
@role_required('admin')
def students():
    students_list = query_db("SELECT * FROM students ORDER BY roll_number ASC")
    return render_template('students.html', students=students_list)

@app.route('/dashboard')
@login_required
def dashboard():
    role = session.get('role')
    user_id = session.get('user_id')
    
    if role == 'admin':
        # Admin statistics
        total_students = query_db("SELECT COUNT(*) as count FROM students", one=True)['count']
        total_assignments = query_db("SELECT COUNT(*) as count FROM assignments", one=True)['count']
        total_notes = query_db("SELECT COUNT(DISTINCT module_number) as count FROM course_notes", one=True)['count']
        pending_grades = query_db("SELECT COUNT(*) as count FROM submissions WHERE status = 'submitted'", one=True)['count']
        
        # Calc average attendance
        avg_attendance_row = query_db("SELECT AVG(attendance_percentage) as avg FROM students", one=True)
        avg_attendance = round(avg_attendance_row['avg'], 1) if avg_attendance_row['avg'] else 100.0
        
        # Grade ranges count (90-100, 80-89, 70-79, 60-69, <60)
        grade_dist = [
            query_db("SELECT COUNT(*) as count FROM submissions WHERE marks >= 90", one=True)['count'],
            query_db("SELECT COUNT(*) as count FROM submissions WHERE marks >= 80 AND marks < 90", one=True)['count'],
            query_db("SELECT COUNT(*) as count FROM submissions WHERE marks >= 70 AND marks < 80", one=True)['count'],
            query_db("SELECT COUNT(*) as count FROM submissions WHERE marks >= 60 AND marks < 70", one=True)['count'],
            query_db("SELECT COUNT(*) as count FROM submissions WHERE marks < 60 AND marks IS NOT NULL", one=True)['count']
        ]
        
        stats = {
            'total_students': total_students, 'total_assignments': total_assignments,
            'total_notes': total_notes, 'pending_grades': pending_grades,
            'avg_attendance': avg_attendance, 'grade_distribution': grade_dist
        }
        
        recent_submissions = query_db("""
            SELECT s.*, st.name as student_name, a.title as assignment_title
            FROM submissions s
            JOIN students st ON s.student_id = st.id
            JOIN assignments a ON s.assignment_id = a.id
            ORDER BY s.submission_date DESC LIMIT 5
        """)
        
        logs = query_db("SELECT * FROM activity_logs ORDER BY timestamp DESC LIMIT 8")
        
        return render_template('dashboard.html', stats=stats, recent_submissions=recent_submissions, logs=logs)
        
    else:
        # Student statistics
        student = query_db("SELECT * FROM students WHERE user_id = ?", (user_id,), one=True)
        if not student:
            flash('Student profile not found.', 'danger')
            return redirect(url_for('index'))
            
        student_id = student['id']
        total_assignments = query_db("SELECT COUNT(*) as count FROM assignments", one=True)['count']
        submitted_count = query_db("SELECT COUNT(*) as count FROM submissions WHERE student_id = ?", (student_id,), one=True)['count']
        
        avg_grade_row = query_db("SELECT AVG(marks) as avg FROM submissions WHERE student_id = ?", (student_id,), one=True)
        avg_grade = avg_grade_row['avg'] if avg_grade_row['avg'] else None
        
        # Deadlines list
        deadlines = query_db("""
            SELECT a.*, s.status as sub_status 
            FROM assignments a
            LEFT JOIN submissions s ON a.id = s.assignment_id AND s.student_id = ?
            ORDER BY a.due_date ASC LIMIT 5
        """, (student_id,))
        
        # Grade history progress & class average
        performance_data = query_db("""
            SELECT a.title, s.marks, 
                   (SELECT AVG(marks) FROM submissions WHERE assignment_id = a.id) as avg_marks
            FROM assignments a
            JOIN submissions s ON a.id = s.assignment_id
            WHERE s.student_id = ? AND s.status = 'graded'
            ORDER BY a.due_date ASC
        """, (student_id,))
        
        perf_labels = [row['title'] for row in performance_data]
        perf_scores = [row['marks'] for row in performance_data]
        perf_averages = [round(row['avg_marks'], 1) if row['avg_marks'] else 0 for row in performance_data]
        
        stats = {
            'total_assignments': total_assignments, 'submitted_count': submitted_count,
            'avg_grade': avg_grade, 'perf_labels': perf_labels, 'perf_scores': perf_scores,
            'perf_averages': perf_averages
        }
        
        return render_template('dashboard.html', student=student, stats=stats, deadlines=deadlines)

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ==================== SEARCH ROUTE ====================
@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    results = []
    if query:
        # Search Course Notes
        notes_matches = query_db("""
            SELECT id, title, description as snippet, module_number, 'notes' as type, created_at as meta 
            FROM course_notes 
            WHERE title LIKE ? OR description LIKE ?
        """, (f"%{query}%", f"%{query}%"))
        
        # Search Assignments
        assign_matches = query_db("""
            SELECT id, title, description as snippet, 0 as module_number, 'assignment' as type, due_date as meta 
            FROM assignments 
            WHERE title LIKE ? OR description LIKE ?
        """, (f"%{query}%", f"%{query}%"))
        
        # Search Announcements
        announcement_matches = query_db("""
            SELECT id, title, content as snippet, 0 as module_number, 'announcement' as type, created_at as meta 
            FROM announcements 
            WHERE title LIKE ? OR content LIKE ?
        """, (f"%{query}%", f"%{query}%"))
        
        results = notes_matches + assign_matches + announcement_matches
        
    return render_template('search.html', query=query, results=results)

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        
        user = query_db("SELECT * FROM users WHERE username = ?", (username,), one=True)
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['email'] = user['email']
            
            log_activity(user['id'], f"Logged in from portal.")
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    user_id = session.get('user_id')
    if user_id:
        log_activity(user_id, "Logged out from portal.")
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('index'))

# ==================== POSTS & ANNOUNCEMENTS (Admin Only) ====================

@app.route('/post_announcement', methods=['POST'])
@role_required('admin')
def post_announcement():
    title = request.form['title'].strip()
    content = request.form['content'].strip()
    
    if title and content:
        execute_db("INSERT INTO announcements (title, content) VALUES (?, ?)", (title, content))
        log_activity(session['user_id'], f"Posted announcement: {title}")
        flash('Announcement posted successfully!', 'success')
    else:
        flash('Fields cannot be empty.', 'danger')
        
    return redirect(url_for('index'))

@app.route('/delete_announcement/<int:announcement_id>', methods=['POST'])
@role_required('admin')
def delete_announcement(announcement_id):
    execute_db("DELETE FROM announcements WHERE id = ?", (announcement_id,))
    log_activity(session['user_id'], f"Deleted announcement ID {announcement_id}")
    flash('Announcement deleted.', 'success')
    return redirect(url_for('index'))

# ==================== LECTURE NOTES CONTROLLERS ====================

@app.route('/upload_notes', methods=['POST'])
@role_required('admin')
def upload_notes():
    title = request.form['title'].strip()
    module_number = request.form['module_number']
    description = request.form['description'].strip()
    video_url = request.form.get('video_url', '').strip()
    
    pdf_file = request.files.get('pdf_file')
    ppt_file = request.files.get('ppt_file')
    
    pdf_filename = None
    ppt_filename = None
    
    # Save PDF
    if pdf_file and allowed_file(pdf_file.filename):
        pdf_filename = secure_filename(f"mod{module_number}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{pdf_file.filename}")
        pdf_file.save(os.path.join(UPLOAD_NOTES_DIR, pdf_filename))
        
    # Save PPT
    if ppt_file and allowed_file(ppt_file.filename):
        ppt_filename = secure_filename(f"mod{module_number}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{ppt_file.filename}")
        ppt_file.save(os.path.join(UPLOAD_NOTES_DIR, ppt_filename))
        
    execute_db("""
        INSERT INTO course_notes (title, module_number, description, pdf_path, ppt_path, video_url)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, module_number, description, pdf_filename, ppt_filename, video_url if video_url else None))
    
    log_activity(session['user_id'], f"Uploaded course notes for Module {module_number}: {title}")
    flash('Lecture notes published successfully!', 'success')
    return redirect(url_for('notes'))

@app.route('/delete_note/<int:note_id>', methods=['POST'])
@role_required('admin')
def delete_note(note_id):
    note = query_db("SELECT * FROM course_notes WHERE id = ?", (note_id,), one=True)
    if note:
        # Delete local files if they exist
        for filepath in [note['pdf_path'], note['ppt_path']]:
            if filepath:
                full_path = os.path.join(UPLOAD_NOTES_DIR, filepath)
                if os.path.exists(full_path):
                    os.remove(full_path)
                    
        execute_db("DELETE FROM course_notes WHERE id = ?", (note_id,))
        log_activity(session['user_id'], f"Deleted note ID {note_id}: {note['title']}")
        flash('Lecture material deleted.', 'success')
    return redirect(url_for('notes'))

@app.route('/download/note/<filename>')
def download_note_file(filename):
    return send_from_directory(UPLOAD_NOTES_DIR, filename, as_attachment=True)

# ==================== ASSIGNMENTS CONTROLLERS ====================

@app.route('/create_assignment', methods=['POST'])
@role_required('admin')
def create_assignment():
    title = request.form['title'].strip()
    description = request.form['description'].strip()
    due_date = request.form['due_date']
    max_marks = request.form.get('max_marks', 100)
    pdf_file = request.files.get('pdf_file')
    
    pdf_filename = None
    if pdf_file and allowed_file(pdf_file.filename):
        pdf_filename = secure_filename(f"assign_{datetime.now().strftime('%Y%m%d%H%M%S')}_{pdf_file.filename}")
        pdf_file.save(os.path.join(UPLOAD_NOTES_DIR, pdf_filename))  # Instructions saved in notes folder
        
    execute_db("""
        INSERT INTO assignments (title, description, due_date, pdf_path, max_marks)
        VALUES (?, ?, ?, ?, ?)
    """, (title, description, due_date, pdf_filename, max_marks))
    
    log_activity(session['user_id'], f"Created assignment: {title}")
    flash('New assignment published.', 'success')
    return redirect(url_for('assignments'))

@app.route('/delete_assignment/<int:assignment_id>', methods=['POST'])
@role_required('admin')
def delete_assignment(assignment_id):
    assign = query_db("SELECT * FROM assignments WHERE id = ?", (assignment_id,), one=True)
    if assign:
        # Delete guidelines PDF
        if assign['pdf_path']:
            full_path = os.path.join(UPLOAD_NOTES_DIR, assign['pdf_path'])
            if os.path.exists(full_path):
                os.remove(full_path)
                
        # Also clean up student submissions files
        subs = query_db("SELECT file_path FROM submissions WHERE assignment_id = ?", (assignment_id,))
        for sub in subs:
            sub_file = os.path.join(UPLOAD_SUBMISSIONS_DIR, sub['file_path'])
            if os.path.exists(sub_file):
                os.remove(sub_file)
                
        execute_db("DELETE FROM assignments WHERE id = ?", (assignment_id,))
        log_activity(session['user_id'], f"Deleted assignment ID {assignment_id}: {assign['title']}")
        flash('Assignment deleted.', 'success')
    return redirect(url_for('assignments'))

@app.route('/download/assignment/<filename>')
def download_assignment_file(filename):
    return send_from_directory(UPLOAD_NOTES_DIR, filename, as_attachment=True)

# ==================== STUDENT SUBMISSIONS ====================

@app.route('/submit_assignment/<int:assignment_id>', methods=['POST'])
@role_required('student')
def submit_assignment(assignment_id):
    user_id = session.get('user_id')
    student = query_db("SELECT id, name FROM students WHERE user_id = ?", (user_id,), one=True)
    if not student:
        flash('Profile not configured for submissions.', 'danger')
        return redirect(url_for('assignments'))
        
    pdf_file = request.files.get('submission_file')
    if pdf_file and allowed_file(pdf_file.filename):
        # Create submission filename
        filename = secure_filename(f"sub_{assignment_id}_{student['id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf")
        pdf_file.save(os.path.join(UPLOAD_SUBMISSIONS_DIR, filename))
        
        # Check if already submitted and overwrite, or insert new
        existing = query_db("SELECT id, file_path FROM submissions WHERE assignment_id = ? AND student_id = ?", 
                            (assignment_id, student['id']), one=True)
        if existing:
            # Delete old file
            old_file_path = os.path.join(UPLOAD_SUBMISSIONS_DIR, existing['file_path'])
            if os.path.exists(old_file_path):
                os.remove(old_file_path)
            
            execute_db("""
                UPDATE submissions 
                SET file_path = ?, submission_date = CURRENT_TIMESTAMP, status = 'submitted'
                WHERE id = ?
            """, (filename, existing['id']))
        else:
            execute_db("""
                INSERT INTO submissions (assignment_id, student_id, file_path)
                VALUES (?, ?, ?)
            """, (assignment_id, student['id'], filename))
            
        log_activity(user_id, f"Submitted assignment ID {assignment_id}.")
        flash('Assignment submitted successfully!', 'success')
    else:
        flash('Invalid file format. Upload PDF submissions only.', 'danger')
        
    return redirect(url_for('assignments'))

@app.route('/download/submission/<filename>')
@login_required
def download_submission_file(filename):
    # Restrict submissions access to admins and the submission owner student
    role = session.get('role')
    user_id = session.get('user_id')
    
    if role == 'admin':
        return send_from_directory(UPLOAD_SUBMISSIONS_DIR, filename, as_attachment=True)
        
    # Check if this student owns this file
    student = query_db("SELECT id FROM students WHERE user_id = ?", (user_id,), one=True)
    if student:
        sub_exists = query_db("SELECT id FROM submissions WHERE student_id = ? AND file_path = ?", 
                              (student['id'], filename), one=True)
        if sub_exists:
            return send_from_directory(UPLOAD_SUBMISSIONS_DIR, filename, as_attachment=True)
            
    flash('Access denied.', 'danger')
    return redirect(url_for('index'))

@app.route('/grade_submission', methods=['POST'])
@role_required('admin')
def grade_submission():
    submission_id = request.form['submission_id']
    marks = request.form['marks']
    feedback = request.form['feedback'].strip()
    
    execute_db("""
        UPDATE submissions 
        SET marks = ?, feedback = ?, status = 'graded' 
        WHERE id = ?
    """, (marks, feedback, submission_id))
    
    log_activity(session['user_id'], f"Graded submission ID {submission_id} with score {marks}.")
    flash('Submission graded successfully!', 'success')
    return redirect(url_for('assignments'))

# ==================== STUDENT CRUD OPERATIONS (Admin Only) ====================

@app.route('/add_student', methods=['POST'])
@role_required('admin')
def add_student():
    username = request.form['username'].strip().lower()
    password = request.form['password']
    name = request.form['name'].strip()
    roll_number = request.form['roll_number'].strip().upper()
    enrollment_number = request.form['enrollment_number'].strip().upper()
    email = request.form['email'].strip()
    phone = request.form['phone'].strip()
    department = request.form['department']
    semester = request.form['semester']
    attendance = request.form.get('attendance_percentage', 100.0)
    
    # 1. Create User entry
    try:
        user_id = execute_db("""
            INSERT INTO users (username, password_hash, role, email) 
            VALUES (?, ?, 'student', ?)
        """, (username, generate_password_hash(password), email))
        
        # 2. Create Student entry
        execute_db("""
            INSERT INTO students (user_id, name, roll_number, enrollment_number, email, phone, department, semester, attendance_percentage)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, name, roll_number, enrollment_number, email, phone, department, semester, attendance))
        
        log_activity(session['user_id'], f"Created student user account: {roll_number} ({name})")
        flash('Student added successfully!', 'success')
    except Exception as e:
        flash(f"Error creating student: {e}", 'danger')
        
    return redirect(url_for('students'))

@app.route('/edit_student', methods=['POST'])
@role_required('admin')
def edit_student():
    student_id = request.form['student_id']
    name = request.form['name'].strip()
    email = request.form['email'].strip()
    phone = request.form['phone'].strip()
    department = request.form['department']
    semester = request.form['semester']
    attendance = request.form['attendance_percentage']
    
    try:
        # Update student record
        execute_db("""
            UPDATE students 
            SET name = ?, email = ?, phone = ?, department = ?, semester = ?, attendance_percentage = ?
            WHERE id = ?
        """, (name, email, phone, department, semester, attendance, student_id))
        
        # Keep user email in sync
        student = query_db("SELECT user_id, roll_number FROM students WHERE id = ?", (student_id,), one=True)
        if student:
            execute_db("UPDATE users SET email = ? WHERE id = ?", (email, student['user_id']))
            log_activity(session['user_id'], f"Modified student profile: {student['roll_number']}")
            
        flash('Student record updated successfully.', 'success')
    except Exception as e:
        flash(f"Error updating record: {e}", 'danger')
        
    return redirect(url_for('students'))

@app.route('/delete_student/<int:student_id>', methods=['POST'])
@role_required('admin')
def delete_student(student_id):
    student = query_db("SELECT user_id, roll_number FROM students WHERE id = ?", (student_id,), one=True)
    if student:
        # Deleting user triggers cascading delete in students, submissions, etc.
        execute_db("DELETE FROM users WHERE id = ?", (student['user_id'],))
        log_activity(session['user_id'], f"Deleted student roll: {student['roll_number']}")
        flash('Student record and user account deleted.', 'success')
    else:
        flash('Record not found.', 'danger')
    return redirect(url_for('students'))

# ==================== STUDENT PROFILE UPDATE ====================

@app.route('/update_profile', methods=['POST'])
@role_required('student')
def update_profile():
    user_id = session.get('user_id')
    email = request.form['email'].strip()
    phone = request.form['phone'].strip()
    
    if email and phone:
        execute_db("UPDATE students SET email = ?, phone = ? WHERE user_id = ?", (email, phone, user_id))
        execute_db("UPDATE users SET email = ? WHERE id = ?", (email, user_id))
        log_activity(user_id, "Updated personal contact information.")
        flash('Profile contact details updated.', 'success')
    else:
        flash('Inputs cannot be empty.', 'danger')
        
    return redirect(url_for('dashboard'))

# ==================== FORMS HANDLERS (Contact & Feedback) ====================

@app.route('/contact/submit', methods=['POST'])
def submit_contact():
    name = request.form['name']
    email = request.form['email']
    message = request.form['message']
    
    # Log contact form submission if logged in, else mock log it
    user_id = session.get('user_id', 1) # Fallback to admin ID for audit trail
    log_activity(user_id, f"Contact message sent by {name} ({email})")
    
    flash('Your message has been sent successfully to Dr. Vance!', 'success')
    return redirect(url_for('contact'))

@app.route('/feedback/submit', methods=['POST'])
def submit_feedback():
    rating = request.form['rating']
    comments = request.form['comments']
    
    user_id = session.get('user_id', 1)
    log_activity(user_id, f"Anonymous feedback submitted (Rating: {rating} stars).")
    
    flash('Thank you! Your anonymous course feedback was successfully submitted.', 'success')
    return redirect(url_for('contact'))

# ==================== UTILITIES (Csv export & Db backup) ====================

@app.route('/students/export/csv')
@role_required('admin')
def export_students_csv():
    # Fetch students
    students_list = query_db("SELECT roll_number, enrollment_number, name, email, phone, department, semester, attendance_percentage FROM students")
    
    # Build CSV in memory
    dest = io.StringIO()
    writer = csv.writer(dest)
    
    # Headers
    writer.writerow(['Roll Number', 'Enrollment Number', 'Name', 'Email Address', 'Phone Number', 'Department', 'Semester', 'Attendance %'])
    for s in students_list:
        writer.writerow([s['roll_number'], s['enrollment_number'], s['name'], s['email'], s['phone'], s['department'], s['semester'], s['attendance_percentage']])
        
    output = make_response(dest.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=students_export.csv"
    output.headers["Content-type"] = "text/csv"
    return output

@app.route('/admin/backup')
@role_required('admin')
def backup_db():
    db_file = os.path.join(BASE_DIR, 'database.db')
    backup_file = os.path.join(BASE_DIR, 'database_backup.db')
    
    try:
        shutil.copyfile(db_file, backup_file)
        log_activity(session['user_id'], "Triggered database backup download.")
        return send_from_directory(BASE_DIR, 'database_backup.db', as_attachment=True)
    except Exception as e:
        flash(f"Database backup error: {e}", 'danger')
        return redirect(url_for('dashboard'))

def make_response(body):
    return Response(body)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

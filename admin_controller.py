from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required
from app.models.section import Section
from app.models.user import User
from app.models.student import Student

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/dashboard")
@login_required
def dashboard():
    from flask import current_app
    try:
        sections = Section.get_all_sections()
        teachers = User.get_all_teachers()
        students = Student.get_students_by_section(None)  # all students
        
        # Convert ObjectId fields to strings
        for section in sections:
            if section.get("_id"):
                section["_id"] = str(section["_id"])
        
        current_app.logger.info("Admin Dashboard loaded successfully")
        return render_template("admin_dashboard.html", sections=sections, teachers=teachers, students=students)
    except Exception as e:
        current_app.logger.error(f"Error loading admin dashboard: {e}")
        import traceback
        current_app.logger.error(traceback.format_exc())
        return f"Error loading dashboard: {e}", 500

@admin_bp.route("/teachers")
@login_required
def teachers():
    from flask import current_app
    try:
        teachers = User.get_all_teachers()
        current_app.logger.info(f"Teachers page loaded with {len(teachers)} teachers")
        return render_template("teachers.html", teachers=teachers)
    except Exception as e:
        current_app.logger.error(f"Error loading teachers: {e}")
        import traceback
        current_app.logger.error(traceback.format_exc())
        return f"Error loading teachers: {e}", 500

@admin_bp.route("/sections")
@login_required
def sections():
    from flask import current_app
    try:
        sections = Section.get_all_sections()
        # Add student count for each section and convert ObjectId to string
        for section in sections:
            if section.get("_id"):
                section_id_for_count = section["_id"]
                section["_id"] = str(section["_id"])
                section['total_students'] = Student.count_students_by_section(section_id_for_count)
            else:
                section['total_students'] = 0
        current_app.logger.info(f"Sections page loaded with {len(sections)} sections")
        return render_template("sections.html", sections=sections)
    except Exception as e:
        current_app.logger.error(f"Error loading sections: {e}")
        import traceback
        current_app.logger.error(traceback.format_exc())
        return f"Error loading sections: {e}", 500

@admin_bp.route("/students")
@login_required
def students():
    from flask import current_app
    try:
        students = Student.get_students_by_section(None)  # all students
        
        # Convert ObjectId fields to strings for template rendering
        for student in students:
            if student.get("_id"):
                student["_id"] = str(student["_id"])
            if student.get("section_id"):
                student["section_id"] = str(student["section_id"])
        
        current_app.logger.info(f"Students page loaded with {len(students)} students")
        return render_template("students.html", students=students)
    except Exception as e:
        current_app.logger.error(f"Error loading students: {e}")
        import traceback
        current_app.logger.error(traceback.format_exc())
        return f"Error loading students: {e}", 500

@admin_bp.route("/marks/<section_id>")
@login_required
def marks(section_id):
    from flask import current_app
    try:
        section = Section.get_section_by_id(section_id)
        students = Student.get_students_by_section(section_id)
        
        # Convert ObjectId fields to strings
        if section and section.get("_id"):
            section["_id"] = str(section["_id"])
        
        for student in students:
            if student.get("_id"):
                student["_id"] = str(student["_id"])
            if student.get("section_id"):
                student["section_id"] = str(student["section_id"])
        
        current_app.logger.info(f"Marks page loaded for section {section_id}")
        return render_template("marks.html", section=section, students=students)
    except Exception as e:
        current_app.logger.error(f"Error loading marks: {e}")
        return f"Error loading marks: {e}", 500

# Add/Edit/Delete functionality
@admin_bp.route("/teachers/add", methods=["GET", "POST"])
@login_required
def add_teacher():
    from flask import current_app, flash
    if request.method == "POST":
        try:
            # Get form data
            teacher_data = {
                "_id": request.form["teacher_id"],
                "name": request.form["name"],
                "email": request.form["email"],
                "role": "teacher",
                "teacher_id": request.form["teacher_id"],
                "subjects": request.form["subjects"].split(","),
                "phone": request.form.get("phone", ""),
                "qualification": request.form.get("qualification", ""),
                "experience": request.form.get("experience", 0)
            }
            
            User.create_user(teacher_data)
            current_app.logger.info(f"Teacher added: {teacher_data['name']}")
            flash(f"Teacher {teacher_data['name']} added successfully!")
            return redirect(url_for("admin.teachers"))
        except Exception as e:
            current_app.logger.error(f"Error adding teacher: {e}")
            flash(f"Error adding teacher: {e}")
    
    current_app.logger.info("Add teacher page accessed")
    return render_template("add_teacher.html")

@admin_bp.route("/teachers/edit/<teacher_id>", methods=["GET", "POST"])
@login_required
def edit_teacher(teacher_id):
    from flask import current_app, flash
    from bson import ObjectId
    from app import mongo
    
    # Find teacher by teacher_id field or _id
    raw = mongo.db.users.find_one({"teacher_id": teacher_id})
    if not raw:
        # Try by _id (convert to ObjectId if needed)
        try:
            raw = mongo.db.users.find_one({"_id": ObjectId(teacher_id)})
        except Exception:
            raw = mongo.db.users.find_one({"_id": teacher_id})
    
    if not raw:
        flash("Teacher not found.")
        return redirect(url_for("admin.teachers"))
    
    teacher_data = User(raw)

    if request.method == "POST":
        try:
            update_data = {
                "name": request.form["name"],
                "email": request.form["email"],
                "subjects": request.form["subjects"].split(","),
                "phone": request.form.get("phone", ""),
                "qualification": request.form.get("qualification", ""),
                "experience": request.form.get("experience", 0)
            }
            # Use the original _id from raw data (ObjectId)
            mongo.db.users.update_one({"_id": raw["_id"]}, {"$set": update_data})
            current_app.logger.info(f"Teacher updated: {teacher_data.teacher_id}")
            flash("Teacher updated successfully!")
            return redirect(url_for("admin.teachers"))
        except Exception as e:
            current_app.logger.error(f"Error updating teacher: {e}")
            import traceback
            current_app.logger.error(traceback.format_exc())
            flash(f"Error updating teacher: {e}")

    current_app.logger.info(f"Edit teacher page accessed for {teacher_id}")
    return render_template("edit_teacher.html", teacher=teacher_data)

@admin_bp.route("/teachers/delete/<teacher_id>", methods=["POST"])
@login_required
def delete_teacher(teacher_id):
    from flask import current_app, flash, redirect, url_for
    from bson import ObjectId
    from app import mongo
    
    # Try to delete by teacher_id field first
    result = mongo.db.users.delete_one({"teacher_id": teacher_id})
    
    if result.deleted_count == 0:
        # Try by _id (convert to ObjectId if needed)
        try:
            result = mongo.db.users.delete_one({"_id": ObjectId(teacher_id)})
        except Exception:
            result = mongo.db.users.delete_one({"_id": teacher_id})
    
    if result.deleted_count > 0:
        flash("Teacher deleted successfully!")
        current_app.logger.info(f"Teacher deleted: {teacher_id}")
    else:
        flash("Teacher not found or could not be deleted.")
        current_app.logger.warning(f"Delete failed for teacher: {teacher_id}")
    
    return redirect(url_for("admin.teachers"))

@admin_bp.route("/sections/add", methods=["GET", "POST"])
@login_required
def add_section():
    from flask import current_app, flash, request, redirect, url_for
    if request.method == "POST":
        try:
            section_data = {
                "_id": request.form["section_id"],
                "class_name": request.form["class_name"],
                "main_teacher_name": request.form.get("main_teacher_name", ""),
                "room_no": request.form.get("room_no", ""),
                "subject_teachers": [s.strip() for s in request.form.get("subject_teachers", "").split(",") if s.strip()]
            }
            Section.create_section(section_data)
            flash(f"Section {section_data['class_name']} added successfully!")
            return redirect(url_for("admin.sections"))
        except Exception as e:
            flash(f"Error adding section: {e}")
    current_app.logger.info("Add section page accessed")
    return render_template("add_section.html")

@admin_bp.route("/sections/edit/<section_id>", methods=["GET", "POST"])
@login_required
def edit_section(section_id):
    from flask import current_app, flash, request, redirect, url_for
    section = Section.get_section_by_id(section_id)
    if not section:
        flash("Section not found.")
        return redirect(url_for("admin.sections"))
    
    # Convert ObjectId to string for template rendering
    if section.get("_id"):
        section["_id"] = str(section["_id"])
    
    if request.method == "POST":
        try:
            update_data = {
                "class_name": request.form["class_name"],
                "main_teacher_name": request.form.get("main_teacher_name", ""),
                "room_no": request.form.get("room_no", ""),
                "subject_teachers": [s.strip() for s in request.form.get("subject_teachers", "").split(",") if s.strip()]
            }
            Section.update_section(section_id, update_data)
            flash("Section updated successfully!")
            return redirect(url_for("admin.sections"))
        except Exception as e:
            flash(f"Error updating section: {e}")
    
    current_app.logger.info(f"Edit section page accessed for {section_id}")
    return render_template("edit_section.html", section=section)

@admin_bp.route("/sections/delete/<section_id>", methods=["POST"])
@login_required
def delete_section(section_id):
    from flask import current_app, flash, redirect, url_for
    try:
        Section.delete_section(section_id)
        flash("Section deleted successfully!")
        current_app.logger.info(f"Section deleted: {section_id}")
    except Exception as e:
        flash(f"Error deleting section: {e}")
        current_app.logger.error(f"Error deleting section: {e}")
    return redirect(url_for("admin.sections"))

@admin_bp.route("/students/add", methods=["GET", "POST"])
@login_required
def add_student():
    from flask import current_app, flash, request, redirect, url_for
    if request.method == "POST":
        try:
            student_data = {
                "roll_no": request.form["roll_no"],
                "name": request.form["name"],
                "father_name": request.form.get("father_name", ""),
                "mother_name": request.form.get("mother_name", ""),
                "dob": request.form.get("dob", ""),
                "email": request.form.get("email", ""),
                "phone": request.form.get("phone", ""),
                "section_id": request.form["section_id"]
            }
            Student.create_student(student_data)
            flash(f"Student {student_data['name']} added successfully!")
            return redirect(url_for("admin.students"))
        except Exception as e:
            flash(f"Error adding student: {e}")
    current_app.logger.info("Add student page accessed")
    return render_template("add_student.html")

@admin_bp.route("/students/edit/<student_id>", methods=["GET", "POST"])
@login_required
def edit_student(student_id):
    from flask import current_app, flash, request, redirect, url_for
    from bson import ObjectId
    from app import mongo
    
    # Get student by ObjectId
    try:
        student = mongo.db.students.find_one({"_id": ObjectId(student_id)})
    except Exception:
        student = mongo.db.students.find_one({"_id": student_id})
    
    if not student:
        flash("Student not found.")
        current_app.logger.error(f"Student not found: {student_id}")
        return redirect(url_for("admin.students"))
    
    # Store original _id before converting to string
    original_id = student["_id"]
    
    # Convert ObjectId fields to strings for template rendering
    student["_id"] = str(student["_id"])
    if student.get("section_id"):
        student["section_id"] = str(student["section_id"])
    
    if request.method == "POST":
        try:
            update_data = {
                "name": request.form["name"],
                "father_name": request.form.get("father_name", ""),
                "mother_name": request.form.get("mother_name", ""),
                "dob": request.form.get("dob", ""),
                "email": request.form.get("email", ""),
                "phone": request.form.get("phone", ""),
                "section_id": request.form["section_id"]
            }
            
            # Use the original _id (ObjectId)
            result = mongo.db.students.update_one({"_id": original_id}, {"$set": update_data})
            if result.modified_count > 0 or result.matched_count > 0:
                flash("Student updated successfully!")
                current_app.logger.info(f"Student updated: {student['_id']}")
            else:
                flash("No changes were made.")
            return redirect(url_for("admin.students"))
        except Exception as e:
            flash(f"Error updating student: {e}")
            current_app.logger.error(f"Error updating student: {e}")
            import traceback
            current_app.logger.error(traceback.format_exc())
    
    current_app.logger.info(f"Edit student page accessed for {student_id}")
    return render_template("edit_student.html", student=student)

@admin_bp.route("/students/delete/<student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    from flask import current_app, flash, redirect, url_for
    try:
        Student.delete_student(student_id)
        flash("Student deleted successfully!")
        current_app.logger.info(f"Student deleted: {student_id}")
    except Exception as e:
        flash(f"Error deleting student: {e}")
        current_app.logger.error(f"Error deleting student: {e}")
    return redirect(url_for("admin.students"))

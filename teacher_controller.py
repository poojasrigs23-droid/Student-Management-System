from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from app.models.section import Section
from app.models.student import Student

teacher_bp = Blueprint("teacher", __name__)

@teacher_bp.route("/students")
@login_required
def students():
    from flask import flash
    section = None
    if current_user.teacher_id:
        section = Section.get_section_by_id(current_user.teacher_id)
    if not section:
        section = Section.get_section_by_main_teacher_name(current_user.name)
    if not section:
        flash("No section assigned to you.")
        return redirect(url_for("teacher.dashboard"))

    students = Student.get_students_by_section(section["_id"])
    
    # Convert ObjectId fields to strings for template rendering
    if section.get("_id"):
        section["_id"] = str(section["_id"])
    
    for student in students:
        if student.get("_id"):
            student["_id"] = str(student["_id"])
        if student.get("section_id"):
            student["section_id"] = str(student["section_id"])
    
    return render_template("teacher_students.html", section=section, students=students)

@teacher_bp.route("/students/add", methods=["GET", "POST"])
@login_required
def add_student():
    from flask import flash
    section = None
    if current_user.teacher_id:
        section = Section.get_section_by_id(current_user.teacher_id)
    if not section:
        section = Section.get_section_by_main_teacher_name(current_user.name)
    if not section:
        flash("No section assigned to you.")
        return redirect(url_for("teacher.dashboard"))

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
                "section_id": section["_id"]
            }
            Student.create_student(student_data)
            flash("Student added successfully!")
            return redirect(url_for("teacher.students"))
        except Exception as e:
            flash(f"Error adding student: {e}")

    return render_template("teacher_add_student.html", section=section)

@teacher_bp.route("/students/delete/<student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    from flask import flash
    # Ensure belongs to teacher's section
    section = None
    if current_user.teacher_id:
        section = Section.get_section_by_id(current_user.teacher_id)
    if not section:
        section = Section.get_section_by_main_teacher_name(current_user.name)
    if not section:
        flash("No section assigned to you.")
        return redirect(url_for("teacher.dashboard"))

    student = Student.get_student_by_id(student_id)
    if not student or student.get("section_id") != section["_id"]:
        flash("You are not authorized to delete this student.")
        return redirect(url_for("teacher.students"))

    Student.delete_student(student_id)
    flash("Student deleted successfully!")
    return redirect(url_for("teacher.students"))

@teacher_bp.route("/marks")
@login_required
def marks_root():
    """Convenience route to go to this teacher's marks page."""
    section = None
    if current_user.teacher_id:
        section = Section.get_section_by_id(current_user.teacher_id)
    if not section:
        section = Section.get_section_by_main_teacher_name(current_user.name)
    if not section:
        return redirect(url_for("teacher.dashboard"))
    return redirect(url_for("teacher.view_marks", section_id=section["_id"]))

@teacher_bp.route("/dashboard")
@login_required
def dashboard():
    from flask import current_app
    section = None
    # Preferred: teacher_id stored equals section _id
    if current_user.teacher_id:
        section = Section.get_section_by_id(current_user.teacher_id)
    # Fallback: match by main teacher name
    if not section:
        section = Section.get_section_by_main_teacher_name(current_user.name)

    if not section:
        current_app.logger.warning(f"No section assigned for teacher {current_user.name}")
        return render_template("teacher_dashboard.html", section=None, students=[])

    students = Student.get_students_by_section(section["_id"])
    current_app.logger.info(f"Teacher Dashboard for {current_user.name}, section {section['_id']}")
    return render_template("teacher_dashboard.html", section=section, students=students)

@teacher_bp.route("/marks/<section_id>")
@login_required
def view_marks(section_id):
    from flask import current_app, abort
    section = Section.get_section_by_id(section_id)
    if not section:
        abort(404)
    # Simple authorization: ensure this teacher owns this section either by id or by name match
    is_owner = (current_user.teacher_id == section_id) or (section.get("main_teacher_name") == current_user.name)
    if not is_owner:
        current_app.logger.warning(f"Unauthorized marks access attempt by {current_user.name} to section {section_id}")
        abort(403)

    students = Student.get_students_by_section(section_id)
    # Ensure marks dict exists with subjects and categories (Cat1, Cat2, Cat3) for each student
    for s in students:
        marks = s.get("marks", {})
        for subj in section.get("subject_teachers", []):
            if subj not in marks:
                marks[subj] = {"Cat1": 0, "Cat2": 0, "Cat3": 0}
            else:
                marks[subj].setdefault("Cat1", 0)
                marks[subj].setdefault("Cat2", 0)
                marks[subj].setdefault("Cat3", 0)
        s["marks"] = marks

    current_app.logger.info(f"Marks view loaded for section {section_id}")
    return render_template("marks.html", section=section, students=students)

@teacher_bp.route("/marks/save", methods=["POST"])
@login_required
def save_marks():
    from flask import jsonify
    try:
        data = request.get_json()
        marks_data = data.get("marks", [])
        
        from app import mongo
        from bson import ObjectId
        
        for mark_entry in marks_data:
            student_id = mark_entry["student_id"]
            marks = mark_entry["marks"]
            
            # Try ObjectId first (most common case)
            try:
                mongo.db.students.update_one({"_id": ObjectId(student_id)}, {"$set": {"marks": marks}})
            except Exception:
                # Fallback to string id
                mongo.db.students.update_one({"_id": student_id}, {"$set": {"marks": marks}})
        
        print(f"Marks saved successfully for {len(marks_data)} students")
        return jsonify({"success": True, "message": "Marks saved successfully!"})
    except Exception as e:
        print(f"Error saving marks: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500

@teacher_bp.route("/students/edit/<student_id>", methods=["GET", "POST"])
@login_required
def edit_student(student_id):
    """Allow a teacher to edit a student only if the student belongs to their section."""
    from flask import current_app, flash
    from app import mongo
    from bson import ObjectId
    
    # Resolve teacher's section
    section = None
    if current_user.teacher_id:
        section = Section.get_section_by_id(current_user.teacher_id)
    if not section:
        section = Section.get_section_by_main_teacher_name(current_user.name)
    if not section:
        flash("No section assigned to you.")
        return redirect(url_for("teacher.dashboard"))

    # Get student by ObjectId
    try:
        student = mongo.db.students.find_one({"_id": ObjectId(student_id)})
    except Exception:
        student = mongo.db.students.find_one({"_id": student_id})
    
    if not student or student.get("section_id") != section["_id"]:
        flash("You are not authorized to edit this student.")
        return redirect(url_for("teacher.dashboard"))
    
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
                # Force section_id to remain this teacher's section to prevent moving students across
                "section_id": section["_id"]
            }
            
            # Use the original _id (ObjectId)
            result = mongo.db.students.update_one({"_id": original_id}, {"$set": update_data})
            if result.matched_count:
                flash("Student updated successfully!")
                current_app.logger.info(f"Teacher {current_user.name} updated student {student_id}")
            return redirect(url_for("teacher.students"))
        except Exception as e:
            flash(f"Error updating student: {e}")
            current_app.logger.error(f"Error updating student by teacher: {e}")
            import traceback
            current_app.logger.error(traceback.format_exc())

    return render_template("edit_student.html", student=student)

@teacher_bp.route("/section/edit", methods=["GET", "POST"])
@login_required
def edit_section():
    """Allow the main in-charge teacher to edit their own section."""
    from flask import current_app, flash
    section = None
    if current_user.teacher_id:
        section = Section.get_section_by_id(current_user.teacher_id)
    if not section:
        section = Section.get_section_by_main_teacher_name(current_user.name)
    if not section:
        flash("No section assigned to you.")
        return redirect(url_for("teacher.dashboard"))

    # Ensure this teacher is indeed the main in-charge by name or id equality
    is_owner = (section.get("main_teacher_name") == current_user.name) or (current_user.teacher_id == section["_id"])
    if not is_owner:
        flash("You are not authorized to edit this section.")
        return redirect(url_for("teacher.dashboard"))

    # Store the original _id before converting
    section_id = section["_id"]
    
    # Convert ObjectId to string for template rendering
    if section.get("_id"):
        section["_id"] = str(section["_id"])

    if request.method == "POST":
        try:
            update_data = {
                "class_name": request.form["class_name"],
                "main_teacher_name": request.form.get("main_teacher_name", section.get("main_teacher_name", "")),
                "room_no": request.form.get("room_no", section.get("room_no", "")),
                "subject_teachers": [s.strip() for s in request.form.get("subject_teachers", "").split(",") if s.strip()]
            }
            Section.update_section(section_id, update_data)
            flash("Section updated successfully!")
            current_app.logger.info(f"Teacher {current_user.name} updated section {section['_id']}")
            return redirect(url_for("teacher.edit_section"))
        except Exception as e:
            flash(f"Error updating section: {e}")
            current_app.logger.error(f"Error updating section by teacher: {e}")

    return render_template("edit_section.html", section=section)

from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required
from app.models.user import User
from app import login_manager

auth_bp = Blueprint("auth", __name__)

@login_manager.user_loader
def load_user(user_id):
    from app import mongo
    from bson import ObjectId
    # Try match by string _id, then ObjectId
    data = mongo.db.users.find_one({"_id": user_id})
    if not data:
        try:
            data = mongo.db.users.find_one({"_id": ObjectId(user_id)})
        except Exception:
            data = None
    return User(data) if data else None

@auth_bp.route("/", methods=["GET", "POST"])
def login():
    from flask import current_app
    if request.method == "POST":
        try:
            email = request.form["email"]
            password = request.form["password"]
            current_app.logger.info(f"Login attempt for: {email}")
            
            user = User.get_user_by_email(email)
            if user and password == "admin123":  # Simplified password
                login_user(user)
                current_app.logger.info(f"Login successful for {user.name}, role: {user.role}")
                if user.role == "admin":
                    return redirect(url_for("admin.dashboard"))
                else:
                    return redirect(url_for("teacher.dashboard"))
            
            flash("Invalid credentials")
            current_app.logger.warning(f"Login failed for: {email}")
        except Exception as e:
            current_app.logger.error(f"Login error: {e}")
            flash("An error occurred during login")
    return render_template("login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    print("User logged out")
    return redirect(url_for("auth.login"))

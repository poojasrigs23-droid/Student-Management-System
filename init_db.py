"""Initialize database with default admin user"""
from app import create_app, mongo

app = create_app()

with app.app_context():
    # Check if admin already exists
    existing_admin = mongo.db.users.find_one({"email": "admin@school.com"})
    
    if not existing_admin:
        # Create default admin user
        admin_user = {
            "_id": "admin001",
            "name": "Admin",
            "email": "admin@school.com",
            "role": "admin",
            "teacher_id": None,
            "subjects": []
        }
        mongo.db.users.insert_one(admin_user)
        print("✓ Admin user created successfully!")
        print("  Email: admin@school.com")
        print("  Password: admin123")
    else:
        print("✓ Admin user already exists")
        print("  Email: admin@school.com")
        print("  Password: admin123")

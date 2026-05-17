from app import mongo
from flask_login import UserMixin

class User(UserMixin):
    def __init__(self, data):
        self.id = str(data["_id"])
        self.name = data["name"]
        self.email = data["email"]
        self.role = data["role"]
        self.teacher_id = data.get("teacher_id", None)
        self.subjects = data.get("subjects", [])
        self.phone = data.get("phone", "")
        self.qualification = data.get("qualification", "")
        self.experience = data.get("experience", "")

    @staticmethod
    def get_user_by_email(email):
        user_data = mongo.db.users.find_one({"email": email})
        if user_data:
            return User(user_data)
        return None

    @staticmethod
    def create_user(data):
        mongo.db.users.insert_one(data)

    @staticmethod
    def get_all_teachers():
        teachers_data = mongo.db.users.find({"role": "teacher"})
        return [User(teacher) for teacher in teachers_data]

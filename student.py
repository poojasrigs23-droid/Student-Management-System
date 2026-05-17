from app import mongo

class Student:
    @staticmethod
    def get_students_by_section(section_id):
        if section_id is None:
            # Return all students
            return list(mongo.db.students.find())
        return list(mongo.db.students.find({"section_id": section_id}))

    @staticmethod
    def get_student_by_id(student_id):
        from bson import ObjectId
        # Try as string first
        student = mongo.db.students.find_one({"_id": student_id})
        if not student:
            # Try as ObjectId
            try:
                student = mongo.db.students.find_one({"_id": ObjectId(student_id)})
            except:
                pass
        return student

    @staticmethod
    def create_student(data):
        mongo.db.students.insert_one(data)

    @staticmethod
    def update_student(student_id, data):
        from bson import ObjectId
        # Try as string first
        result = mongo.db.students.update_one({"_id": student_id}, {"$set": data})
        if result.matched_count == 0:
            # Try as ObjectId
            try:
                result = mongo.db.students.update_one({"_id": ObjectId(student_id)}, {"$set": data})
            except:
                pass
        return result

    @staticmethod
    def delete_student(student_id):
        mongo.db.students.delete_one({"_id": student_id})
    
    @staticmethod
    def count_students_by_section(section_id):
        return mongo.db.students.count_documents({"section_id": section_id})

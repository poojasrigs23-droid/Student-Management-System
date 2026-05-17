from app import mongo

class Section:
    @staticmethod
    def get_all_sections():
        return list(mongo.db.sections.find())

    @staticmethod
    def get_section_by_id(section_id):
        return mongo.db.sections.find_one({"_id": section_id})

    @staticmethod
    def get_section_by_main_teacher_name(name: str):
        """Find the section where this teacher is the main in-charge.
        Falls back to None if not found.
        """
        return mongo.db.sections.find_one({"main_teacher_name": name})

    @staticmethod
    def create_section(data):
        mongo.db.sections.insert_one(data)

    @staticmethod
    def update_section(section_id, data):
        mongo.db.sections.update_one({"_id": section_id}, {"$set": data})

    @staticmethod
    def delete_section(section_id):
        mongo.db.sections.delete_one({"_id": section_id})

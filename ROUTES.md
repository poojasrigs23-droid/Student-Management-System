# Student Management System - Routes Documentation

## Authentication Routes (auth_bp)
- `GET/POST /` - Login page
- `GET /logout` - Logout user

## Admin Routes (admin_bp) - Prefix: /admin
- `GET /admin/dashboard` - Admin dashboard with statistics
- `GET /admin/teachers` - View all teachers
- `GET /admin/sections` - View all sections
- `GET /admin/students` - View all students
- `GET /admin/marks/<section_id>` - View marks for a specific section

## Teacher Routes (teacher_bp) - Prefix: /teacher
- `GET /teacher/dashboard` - Teacher dashboard
- `GET /teacher/marks/<section_id>` - View marks for their section
- `POST /teacher/marks/save` - Save marks (JSON endpoint)

## Logging

### Server-Side Logs Location:
- **Debug Mode**: Console output (terminal where Flask is running)
- **Production Mode**: `logs/app.log` file

### Log Levels:
- INFO: Normal operations (logins, page loads)
- WARNING: Failed login attempts
- ERROR: Exceptions and errors

### How to View Logs:
1. **Console**: Check the terminal where `python run.py` is running
2. **File**: Check `logs/app.log` (created in production mode)

### Example Log Entries:
```
2025-10-15 15:39:05 INFO: Login attempt for: admin@school.com
2025-10-15 15:39:05 INFO: Login successful for Admin, role: admin
2025-10-15 15:39:05 INFO: Admin Dashboard loaded successfully
2025-10-15 15:39:10 ERROR: Error loading marks: Section not found
```

## Database Collections:
- `users` - Store admin and teacher users
- `students` - Store student information and marks
- `sections` - Store section/class information

## Default Login:
- Email: admin@school.com
- Password: admin123

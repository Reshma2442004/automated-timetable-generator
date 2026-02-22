"""
Management commands for setting up sample data
Run these commands after migrations to populate the database with sample data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import Department, Teacher, Student, Batch
from timetable.models import Subject, Room, TimeSlot, TeacherSubject, Constraint

User = get_user_model()

def create_sample_data():
    # Create admin user
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@scheduleease.com',
            'first_name': 'Admin',
            'last_name': 'User',
            'user_type': 'admin',
            'is_staff': True,
            'is_superuser': True
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()

    # Create departments
    cse_dept, _ = Department.objects.get_or_create(
        code='CSE',
        defaults={'name': 'Computer Science Engineering'}
    )
    
    ece_dept, _ = Department.objects.get_or_create(
        code='ECE',
        defaults={'name': 'Electronics & Communication Engineering'}
    )

    # Create teacher users and profiles
    teacher_data = [
        {'username': 'teacher1', 'name': 'Dr. John Smith', 'dept': cse_dept, 'id': 'T001'},
        {'username': 'teacher2', 'name': 'Prof. Jane Doe', 'dept': cse_dept, 'id': 'T002'},
        {'username': 'teacher3', 'name': 'Dr. Mike Johnson', 'dept': ece_dept, 'id': 'T003'},
    ]

    for data in teacher_data:
        user, created = User.objects.get_or_create(
            username=data['username'],
            defaults={
                'email': f"{data['username']}@scheduleease.com",
                'first_name': data['name'].split()[1],
                'last_name': data['name'].split()[-1],
                'user_type': 'teacher'
            }
        )
        if created:
            user.set_password('teacher123')
            user.save()
        
        Teacher.objects.get_or_create(
            user=user,
            defaults={
                'teacher_id': data['id'],
                'department': data['dept'],
                'max_hours_per_week': 20,
                'max_hours_per_day': 6
            }
        )

    # Create batches
    batches_data = [
        {'id': 'CSE-A', 'dept': cse_dept, 'sem': 5, 'strength': 60},
        {'id': 'CSE-B', 'dept': cse_dept, 'sem': 5, 'strength': 58},
        {'id': 'ECE-A', 'dept': ece_dept, 'sem': 5, 'strength': 55},
    ]

    for data in batches_data:
        Batch.objects.get_or_create(
            batch_id=data['id'],
            defaults={
                'department': data['dept'],
                'semester': data['sem'],
                'strength': data['strength']
            }
        )

    # Create student user
    student_user, created = User.objects.get_or_create(
        username='student',
        defaults={
            'email': 'student@scheduleease.com',
            'first_name': 'Student',
            'last_name': 'User',
            'user_type': 'student'
        }
    )
    if created:
        student_user.set_password('student123')
        student_user.save()
    
    cse_a_batch = Batch.objects.get(batch_id='CSE-A')
    Student.objects.get_or_create(
        user=student_user,
        defaults={
            'roll_no': 'CSE001',
            'batch': cse_a_batch
        }
    )

    # Create subjects
    subjects_data = [
        {'id': 'CS501', 'name': 'Database Management Systems', 'code': 'DBMS', 'type': 'lecture', 'credits': 4, 'dept': cse_dept},
        {'id': 'CS502', 'name': 'Operating Systems', 'code': 'OS', 'type': 'lecture', 'credits': 4, 'dept': cse_dept},
        {'id': 'CS503', 'name': 'DBMS Lab', 'code': 'DBMS-L', 'type': 'lab', 'credits': 2, 'dept': cse_dept},
        {'id': 'EC501', 'name': 'Digital Signal Processing', 'code': 'DSP', 'type': 'lecture', 'credits': 4, 'dept': ece_dept},
    ]

    for data in subjects_data:
        Subject.objects.get_or_create(
            subject_id=data['id'],
            defaults={
                'name': data['name'],
                'code': data['code'],
                'department': data['dept'],
                'semester': 5,
                'subject_type': data['type'],
                'credit_hours': data['credits']
            }
        )

    # Create rooms
    rooms_data = [
        {'id': 'R101', 'name': 'Room 101', 'type': 'classroom', 'capacity': 60},
        {'id': 'R102', 'name': 'Room 102', 'type': 'classroom', 'capacity': 60},
        {'id': 'L201', 'name': 'Computer Lab 1', 'type': 'lab', 'capacity': 30},
        {'id': 'L202', 'name': 'Computer Lab 2', 'type': 'lab', 'capacity': 30},
    ]

    for data in rooms_data:
        Room.objects.get_or_create(
            room_id=data['id'],
            defaults={
                'name': data['name'],
                'room_type': data['type'],
                'capacity': data['capacity'],
                'department': cse_dept
            }
        )

    # Create time slots
    time_slots = [
        {'day': 'monday', 'start': '09:00', 'end': '10:00', 'slot': 1},
        {'day': 'monday', 'start': '10:00', 'end': '11:00', 'slot': 2},
        {'day': 'monday', 'start': '11:00', 'end': '12:00', 'slot': 3},
        {'day': 'monday', 'start': '14:00', 'end': '15:00', 'slot': 4},
        {'day': 'tuesday', 'start': '09:00', 'end': '10:00', 'slot': 1},
        {'day': 'tuesday', 'start': '10:00', 'end': '11:00', 'slot': 2},
    ]

    for slot_data in time_slots:
        TimeSlot.objects.get_or_create(
            day=slot_data['day'],
            slot_number=slot_data['slot'],
            defaults={
                'start_time': slot_data['start'],
                'end_time': slot_data['end']
            }
        )

    # Create default constraint
    Constraint.objects.get_or_create(
        name='Default Constraints',
        defaults={
            'description': 'Default scheduling constraints',
            'max_classes_per_day_teacher': 6,
            'max_classes_per_day_batch': 8,
            'lab_consecutive_slots': 2,
            'is_active': True
        }
    )

    print("Sample data created successfully!")

if __name__ == '__main__':
    create_sample_data()
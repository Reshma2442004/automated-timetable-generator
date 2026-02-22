import random
from .models import Subject, Room, TimeSlot, Timetable, TimetableEntry
from accounts.models import Teacher, Batch

def generate_simple_timetable(semester, academic_year):
    """Simple timetable generator without genetic algorithm"""
    
    # Get data
    subjects = Subject.objects.filter(semester=semester)
    teachers = Teacher.objects.all()
    rooms = Room.objects.all()
    batches = Batch.objects.filter(semester=semester)
    time_slots = TimeSlot.objects.all()
    
    print(f"Found: {subjects.count()} subjects, {teachers.count()} teachers, {rooms.count()} rooms, {batches.count()} batches, {time_slots.count()} time slots")
    
    if not subjects.exists():
        raise Exception("No subjects found for semester " + str(semester))
    if not teachers.exists():
        raise Exception("No teachers found")
    if not rooms.exists():
        raise Exception("No rooms found")
    if not batches.exists():
        raise Exception("No batches found for semester " + str(semester))
    if not time_slots.exists():
        raise Exception("No time slots found")
    
    # Create timetable
    timetable = Timetable.objects.create(
        name=f"Timetable - Semester {semester} - {academic_year}",
        semester=semester,
        academic_year=academic_year,
        is_published=False
    )
    
    print(f"Created timetable: {timetable.name}")
    
    # Generate entries
    total_entries = 0
    for batch in batches:
        print(f"Processing batch: {batch.batch_id}")
        batch_subjects = subjects.filter(department=batch.department)
        
        for subject in batch_subjects:
            print(f"  Processing subject: {subject.name} ({subject.subject_type})")
            
            # Get available teachers for this department
            available_teachers = teachers.filter(department=batch.department)
            if not available_teachers.exists():
                available_teachers = teachers.all()
            
            # Get suitable rooms
            suitable_rooms = rooms.filter(room_type=subject.subject_type)
            if not suitable_rooms.exists():
                suitable_rooms = rooms.filter(room_type='classroom')
            
            # Create classes based on credit hours
            classes_needed = min(subject.credit_hours, 3)  # Limit to 3 classes per subject
            
            created_classes = 0
            attempts = 0
            max_attempts = 30
            
            while created_classes < classes_needed and attempts < max_attempts:
                attempts += 1
                
                teacher = random.choice(available_teachers)
                room = random.choice(suitable_rooms)
                time_slot = random.choice(time_slots)
                
                # Check if slot is already taken for this batch
                existing = TimetableEntry.objects.filter(
                    timetable=timetable,
                    time_slot=time_slot,
                    batch=batch
                ).exists()
                
                if not existing:
                    entry = TimetableEntry.objects.create(
                        timetable=timetable,
                        time_slot=time_slot,
                        subject=subject,
                        teacher=teacher,
                        batch=batch,
                        room=room
                    )
                    created_classes += 1
                    total_entries += 1
                    print(f"    Created entry: {subject.name} - {time_slot.day} {time_slot.slot_number}")
    
    print(f"Total entries created: {total_entries}")
    return timetable
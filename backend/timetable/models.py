from django.db import models
from accounts.models import Teacher, Batch, Department

class Subject(models.Model):
    SUBJECT_TYPES = (
        ('lecture', 'Lecture'),
        ('lab', 'Lab'),
        ('tutorial', 'Tutorial'),
    )
    
    subject_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    semester = models.IntegerField()
    subject_type = models.CharField(max_length=10, choices=SUBJECT_TYPES)
    credit_hours = models.IntegerField()
    
    def __str__(self):
        return f"{self.name} ({self.code})"

class Room(models.Model):
    ROOM_TYPES = (
        ('classroom', 'Classroom'),
        ('lab', 'Lab'),
        ('seminar', 'Seminar Hall'),
    )
    
    room_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    room_type = models.CharField(max_length=10, choices=ROOM_TYPES)
    capacity = models.IntegerField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.room_id})"

class TeacherSubject(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ['teacher', 'subject']

class TimeSlot(models.Model):
    DAYS = (
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
    )
    
    day = models.CharField(max_length=10, choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_number = models.IntegerField()
    
    class Meta:
        unique_together = ['day', 'slot_number']
    
    def __str__(self):
        return f"{self.day.title()} {self.start_time}-{self.end_time}"

class TeacherAvailability(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE)
    is_available = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['teacher', 'time_slot']

class Constraint(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    max_classes_per_day_teacher = models.IntegerField(default=6)
    max_classes_per_day_batch = models.IntegerField(default=8)
    lab_consecutive_slots = models.IntegerField(default=2)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name

class Timetable(models.Model):
    name = models.CharField(max_length=100)
    semester = models.IntegerField()
    academic_year = models.CharField(max_length=20)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.academic_year}"

class TimetableEntry(models.Model):
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE)
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ['timetable', 'time_slot', 'batch']
    
    def __str__(self):
        return f"{self.batch} - {self.subject} - {self.time_slot}"

class Holiday(models.Model):
    name = models.CharField(max_length=100)
    date = models.DateField()
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.name} - {self.date}"

class Leave(models.Model):
    LEAVE_STATUS = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=LEAVE_STATUS, default='pending')
    substitute_teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True, related_name='substitute_leaves')
    applied_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.teacher} - {self.start_date} to {self.end_date}"
from django.contrib import admin
from .models import *

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'department', 'semester', 'subject_type', 'credit_hours']
    list_filter = ['department', 'semester', 'subject_type']
    search_fields = ['name', 'code']

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'room_id', 'room_type', 'capacity', 'department']
    list_filter = ['room_type', 'department']
    search_fields = ['name', 'room_id']

@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ['day', 'start_time', 'end_time', 'slot_number']
    list_filter = ['day']
    ordering = ['day', 'slot_number']

@admin.register(TeacherSubject)
class TeacherSubjectAdmin(admin.ModelAdmin):
    list_display = ['teacher', 'subject']
    list_filter = ['subject__department']

@admin.register(TeacherAvailability)
class TeacherAvailabilityAdmin(admin.ModelAdmin):
    list_display = ['teacher', 'time_slot', 'is_available']
    list_filter = ['is_available', 'time_slot__day']

@admin.register(Constraint)
class ConstraintAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active']
    list_filter = ['is_active']

@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ['name', 'semester', 'academic_year', 'is_published', 'created_at']
    list_filter = ['semester', 'is_published']
    search_fields = ['name', 'academic_year']

@admin.register(TimetableEntry)
class TimetableEntryAdmin(admin.ModelAdmin):
    list_display = ['timetable', 'batch', 'subject', 'teacher', 'room', 'time_slot']
    list_filter = ['timetable', 'batch', 'time_slot__day']
    search_fields = ['subject__name', 'teacher__user__first_name']

@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ['name', 'date']
    ordering = ['date']

@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ['teacher', 'start_date', 'end_date', 'status', 'substitute_teacher']
    list_filter = ['status']
    ordering = ['-applied_at']
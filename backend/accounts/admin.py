from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Teacher, Department, Batch

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'user_type', 'is_active']
    list_filter = ['user_type', 'is_active', 'date_joined']
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('user_type', 'phone', 'profile_picture')}),
    )

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'head']
    search_fields = ['name', 'code']

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['user', 'teacher_id', 'department', 'max_hours_per_week']
    list_filter = ['department']
    search_fields = ['teacher_id', 'user__first_name', 'user__last_name']

@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ['batch_id', 'department', 'semester', 'strength']
    list_filter = ['department', 'semester']
    search_fields = ['batch_id']
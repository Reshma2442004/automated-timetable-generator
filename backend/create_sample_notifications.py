from django.contrib.auth import get_user_model
from notifications.models import Notification, Announcement
from accounts.models import Batch

User = get_user_model()

def create_sample_notifications():
    # Get users
    admin_user = User.objects.filter(user_type='admin').first()
    teacher_user = User.objects.filter(user_type='teacher').first()
    student_user = User.objects.filter(user_type='student').first()
    
    # Get batch
    batch = Batch.objects.first()
    
    if admin_user:
        # Create notifications
        Notification.objects.get_or_create(
            title="Timetable Published",
            defaults={
                'message': "New timetable for semester 5 has been published.",
                'notification_type': 'timetable_published',
                'recipient': None,  # Global notification
                'batch': None
            }
        )
        
        # Create announcement
        Announcement.objects.get_or_create(
            title="Welcome to ScheduleEase",
            defaults={
                'content': "Welcome to the new automated timetable management system. Please check your schedules regularly.",
                'author': admin_user,
                'is_global': True
            }
        )
        
        if batch:
            Announcement.objects.get_or_create(
                title="CSE Department Notice",
                defaults={
                    'content': "All CSE students are requested to attend the department meeting on Friday.",
                    'author': admin_user,
                    'is_global': False
                }
            )
            # Add batch to announcement
            announcement = Announcement.objects.get(title="CSE Department Notice")
            announcement.target_batches.add(batch)
    
    print("Sample notifications created!")

if __name__ == '__main__':
    create_sample_notifications()
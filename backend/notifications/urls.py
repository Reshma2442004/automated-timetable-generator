from django.urls import path
from . import views

urlpatterns = [
    path('', views.NotificationListView.as_view(), name='notifications'),
    path('mark-read/<int:notification_id>/', views.mark_notification_read, name='mark-notification-read'),
    path('announcements/', views.AnnouncementListCreateView.as_view(), name='announcements'),
    path('unread-count/', views.unread_count, name='unread-count'),
]
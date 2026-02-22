from django.urls import path
from . import views
from .bulk_upload import bulk_upload_teachers, download_sample_template

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('departments/', views.DepartmentListCreateView.as_view(), name='departments'),
    path('teachers/', views.TeacherListCreateView.as_view(), name='teachers'),
    path('teachers/create/', views.create_teacher, name='create-teacher'),
    path('batches/', views.BatchListCreateView.as_view(), name='batches'),
    path('register/', views.register_user, name='register'),
    path('bulk-upload/teachers/', bulk_upload_teachers, name='bulk-upload-teachers'),
    path('download-template/', download_sample_template, name='download-template'),
]
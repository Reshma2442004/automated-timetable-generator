from django.urls import path
from . import views

urlpatterns = [
    path('subjects/', views.SubjectListCreateView.as_view(), name='subjects'),
    path('rooms/', views.RoomListCreateView.as_view(), name='rooms'),
    path('timeslots/', views.TimeSlotListCreateView.as_view(), name='timeslots'),
    path('teacher-subjects/', views.TeacherSubjectListCreateView.as_view(), name='teacher-subjects'),
    path('teacher-availability/', views.TeacherAvailabilityListCreateView.as_view(), name='teacher-availability'),
    path('constraints/', views.ConstraintListCreateView.as_view(), name='constraints'),
    path('timetables/', views.TimetableListCreateView.as_view(), name='timetables'),
    path('entries/', views.TimetableEntryListView.as_view(), name='timetable-entries'),
    path('generate/', views.generate_timetable, name='generate-timetable'),
    path('publish/<int:timetable_id>/', views.publish_timetable, name='publish-timetable'),
    path('my-timetable/', views.my_timetable, name='my-timetable'),
    path('holidays/', views.HolidayListCreateView.as_view(), name='holidays'),
    path('leaves/', views.LeaveListCreateView.as_view(), name='leaves'),
    path('approve-leave/<int:leave_id>/', views.approve_leave, name='approve-leave'),
]
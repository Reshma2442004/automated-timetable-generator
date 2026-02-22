from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from accounts.models import Teacher
from .models import *
from .serializers import *
from .genetic_algorithm import GeneticAlgorithm
from .simple_generator import generate_simple_timetable

class SubjectListCreateView(generics.ListCreateAPIView):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer

class RoomListCreateView(generics.ListCreateAPIView):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer

class TimeSlotListCreateView(generics.ListCreateAPIView):
    queryset = TimeSlot.objects.all()
    serializer_class = TimeSlotSerializer

class TeacherSubjectListCreateView(generics.ListCreateAPIView):
    queryset = TeacherSubject.objects.all()
    serializer_class = TeacherSubjectSerializer

class TeacherAvailabilityListCreateView(generics.ListCreateAPIView):
    queryset = TeacherAvailability.objects.all()
    serializer_class = TeacherAvailabilitySerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        teacher_id = self.request.query_params.get('teacher_id')
        if teacher_id:
            queryset = queryset.filter(teacher_id=teacher_id)
        return queryset

class ConstraintListCreateView(generics.ListCreateAPIView):
    queryset = Constraint.objects.all()
    serializer_class = ConstraintSerializer

class TimetableListCreateView(generics.ListCreateAPIView):
    queryset = Timetable.objects.all()
    serializer_class = TimetableSerializer

class TimetableEntryListView(generics.ListAPIView):
    queryset = TimetableEntry.objects.all()
    serializer_class = TimetableEntrySerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        timetable_id = self.request.query_params.get('timetable_id')
        batch_id = self.request.query_params.get('batch_id')
        teacher_id = self.request.query_params.get('teacher_id')
        
        if timetable_id:
            queryset = queryset.filter(timetable_id=timetable_id)
        if batch_id:
            queryset = queryset.filter(batch_id=batch_id)
        if teacher_id:
            queryset = queryset.filter(teacher_id=teacher_id)
            
        return queryset.order_by('time_slot__day', 'time_slot__slot_number')

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_timetable(request):
    if request.user.user_type != 'admin':
        return Response({'error': 'Only admin can generate timetable'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    semester = request.data.get('semester')
    academic_year = request.data.get('academic_year')
    
    if not semester or not academic_year:
        return Response({'error': 'Semester and academic year are required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Use simple generator for now
        timetable = generate_simple_timetable(semester, academic_year)
        serializer = TimetableSerializer(timetable)
        return Response(serializer.data)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def publish_timetable(request, timetable_id):
    if request.user.user_type != 'admin':
        return Response({'error': 'Only admin can publish timetable'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    timetable = get_object_or_404(Timetable, id=timetable_id)
    timetable.is_published = True
    timetable.save()
    
    # TODO: Send notifications to teachers
    
    return Response({'message': 'Timetable published successfully'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_timetable(request):
    user = request.user
    
    if user.user_type == 'teacher':
        try:
            teacher = Teacher.objects.get(user=user)
            entries = TimetableEntry.objects.filter(
                teacher=teacher,
                timetable__is_published=True
            ).order_by('time_slot__day', 'time_slot__slot_number')
            serializer = TimetableEntrySerializer(entries, many=True)
            return Response(serializer.data)
        except Teacher.DoesNotExist:
            return Response({'error': 'Teacher profile not found'}, 
                           status=status.HTTP_404_NOT_FOUND)
    else:
        return Response({'error': 'Invalid user type'}, 
                       status=status.HTTP_400_BAD_REQUEST)

class HolidayListCreateView(generics.ListCreateAPIView):
    queryset = Holiday.objects.all()
    serializer_class = HolidaySerializer

class LeaveListCreateView(generics.ListCreateAPIView):
    queryset = Leave.objects.all()
    serializer_class = LeaveSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.user_type == 'teacher':
            try:
                teacher = Teacher.objects.get(user=self.request.user)
                queryset = queryset.filter(teacher=teacher)
            except Teacher.DoesNotExist:
                queryset = queryset.none()
        return queryset
    
    def perform_create(self, serializer):
        if self.request.user.user_type == 'teacher':
            try:
                teacher = Teacher.objects.get(user=self.request.user)
                serializer.save(teacher=teacher)
            except Teacher.DoesNotExist:
                raise ValidationError('Teacher profile not found')
        else:
            raise ValidationError('Only teachers can apply for leave')

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_leave(request, leave_id):
    if request.user.user_type != 'admin':
        return Response({'error': 'Only admin can approve leave'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    leave = get_object_or_404(Leave, id=leave_id)
    leave.status = 'approved'
    
    substitute_teacher_id = request.data.get('substitute_teacher_id')
    if substitute_teacher_id:
        substitute_teacher = get_object_or_404(Teacher, id=substitute_teacher_id)
        leave.substitute_teacher = substitute_teacher
    
    leave.save()
    
    return Response({'message': 'Leave approved successfully'})
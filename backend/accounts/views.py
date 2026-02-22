from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import login, logout
from .models import User, Teacher, Department, Batch
from .serializers import (
    LoginSerializer, UserSerializer, TeacherSerializer, 
    DepartmentSerializer, BatchSerializer
)
from django.contrib.auth.hashers import make_password

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        login(request, user)
        
        user_data = UserSerializer(user).data
        if user.user_type == 'teacher':
            try:
                teacher = Teacher.objects.get(user=user)
                user_data['profile'] = TeacherSerializer(teacher).data
            except Teacher.DoesNotExist:
                pass
        
        return Response({
            'token': token.key,
            'user': user_data
        })
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    try:
        request.user.auth_token.delete()
    except:
        pass
    logout(request)
    return Response({'message': 'Logged out successfully'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    user_data = UserSerializer(request.user).data
    
    if request.user.user_type == 'teacher':
        try:
            teacher = Teacher.objects.get(user=request.user)
            user_data['profile'] = TeacherSerializer(teacher).data
        except Teacher.DoesNotExist:
            pass
    
    return Response(user_data)

class DepartmentListCreateView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_teacher(request):
    try:
        # Create user first
        user = User.objects.create(
            username=request.data.get('username'),
            email=request.data.get('email'),
            first_name=request.data.get('first_name'),
            last_name=request.data.get('last_name'),
            user_type='teacher'
        )
        user.set_password('teacher123')
        user.save()
        
        # Create teacher profile
        teacher = Teacher.objects.create(
            user=user,
            teacher_id=request.data.get('teacher_id'),
            department_id=request.data.get('department'),
            max_hours_per_week=request.data.get('max_hours_per_week', 20)
        )
        
        return Response({
            'id': teacher.id,
            'teacher_id': teacher.teacher_id,
            'user': {
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class TeacherListCreateView(generics.ListCreateAPIView):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer

class BatchListCreateView(generics.ListCreateAPIView):
    queryset = Batch.objects.all()
    serializer_class = BatchSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    data = request.data.copy()
    if 'password' in data:
        data['password'] = make_password(data['password'])
    
    serializer = UserSerializer(data=data)
    if serializer.is_valid():
        user = serializer.save()
        return Response({'id': user.id, 'username': user.username})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
import pandas as pd
import io
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from django.http import HttpResponse
from .models import Department, Teacher
from django.db import transaction

User = get_user_model()

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_upload_teachers(request):
    if request.user.user_type != 'admin':
        return Response({'error': 'Only admins can upload bulk data'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    if 'file' not in request.FILES:
        return Response({'error': 'No file provided'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    file = request.FILES['file']
    
    if not file.name.endswith(('.csv', '.xlsx', '.xls')):
        return Response({'error': 'Only CSV and Excel files are supported'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    try:
        if file.name.endswith('.csv'):
            df = pd.read_csv(io.StringIO(file.read().decode('utf-8')))
        else:
            df = pd.read_excel(file)
        
        required_columns = ['first_name', 'last_name', 'email', 'teacher_id', 'department_code']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return Response({'error': f'Missing columns: {", ".join(missing_columns)}'}, 
                           status=status.HTTP_400_BAD_REQUEST)
        
        success_count = 0
        error_count = 0
        errors = []
        
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    department, _ = Department.objects.get_or_create(
                        code=row['department_code'],
                        defaults={'name': f"{row['department_code']} Department"}
                    )
                    
                    username = row['email'].split('@')[0]
                    user, created = User.objects.get_or_create(
                        username=username,
                        defaults={
                            'email': row['email'],
                            'first_name': row['first_name'],
                            'last_name': row['last_name'],
                            'user_type': 'teacher'
                        }
                    )
                    
                    if created:
                        user.set_password('teacher123')
                        user.save()
                    
                    teacher, teacher_created = Teacher.objects.get_or_create(
                        user=user,
                        defaults={
                            'teacher_id': row['teacher_id'],
                            'department': department,
                            'max_hours_per_week': row.get('max_hours_per_week', 20)
                        }
                    )
                    
                    if teacher_created:
                        success_count += 1
                    else:
                        errors.append(f"Row {index + 1}: Teacher already exists")
                        error_count += 1
                        
                except Exception as e:
                    errors.append(f"Row {index + 1}: {str(e)}")
                    error_count += 1
        
        return Response({
            'message': f'Upload completed. {success_count} teachers created, {error_count} errors',
            'success_count': success_count,
            'error_count': error_count,
            'errors': errors[:10]
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({'error': f'File processing error: {str(e)}'}, 
                       status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_sample_template(request):
    if request.user.user_type != 'admin':
        return Response({'error': 'Only admins can download template'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    csv_content = "first_name,last_name,email,teacher_id,department_code,max_hours_per_week\n"
    csv_content += "John,Doe,john.doe@example.com,T001,CSE,20\n"
    csv_content += "Jane,Smith,jane.smith@example.com,T002,CSE,20\n"
    csv_content += "Mike,Johnson,mike.johnson@example.com,T003,ECE,18\n"
    
    response = HttpResponse(csv_content, content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="teacher_upload_template.csv"'
    
    return response

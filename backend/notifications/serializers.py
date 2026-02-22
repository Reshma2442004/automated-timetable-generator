from rest_framework import serializers
from .models import Notification, Announcement

class NotificationSerializer(serializers.ModelSerializer):
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)
    batch_name = serializers.CharField(source='batch.batch_id', read_only=True)
    
    class Meta:
        model = Notification
        fields = '__all__'

class AnnouncementSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    target_batch_names = serializers.StringRelatedField(source='target_batches', many=True, read_only=True)
    
    class Meta:
        model = Announcement
        fields = '__all__'
        read_only_fields = ('author', 'created_at', 'updated_at')
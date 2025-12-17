from rest_framework import serializers
from .models import Profile, Report, Message


class ProfileSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.username', read_only=True)   # show username
    email = serializers.EmailField(source='user.email', read_only=True)    # show email

    class Meta:
        model = Profile
        fields = [
            'id',
            'user',
            'email',
            'telephone',
            'role',
            'location',
            'poultry_size',
        ]


class ReportSerializer(serializers.ModelSerializer):
    advisor = serializers.CharField(source='advisor.username', read_only=True)

    class Meta:
        model = Report
        fields = ['id', 'advisor', 'title', 'location', 'date', 'file']


class MessageSerializer(serializers.ModelSerializer):
    sender = serializers.CharField(source='sender.username', read_only=True)
    receiver = serializers.CharField(source='receiver.username', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'sender', 'receiver', 'content', 'timestamp']

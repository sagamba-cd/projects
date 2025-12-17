from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser

# Custom User model
class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('farmer', 'Farmer'),
        ('advisor', 'Advisor'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='farmer')

    def __str__(self):
        return f"{self.username} ({self.role})"


# Profile linked to CustomUser
class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    poultry_size = models.IntegerField(blank=True, null=True, default=0)
    role = models.CharField(max_length=20, choices=[('farmer', 'Farmer'), ('advisor', 'Advisor'), ('admin', 'Admin')])

    def __str__(self):
        return f"{self.user.username} - {self.user.role}"
    class Meta:
        verbose_name_plural = "Profiles"


# Messages between users
class Message(models.Model):
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='sent_messages', on_delete=models.CASCADE)
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='received_messages', on_delete=models.CASCADE)
    symptoms = models.TextField(blank=True, null=True)
    affected_birds = models.CharField(max_length=100, blank=True, null=True)
    date_reported = models.DateField(blank=True, null=True)
    reply = models.TextField(blank=True, null=True)   # advisor reply
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username} → {self.receiver.username}"


# Reports created by advisors for farmers
class Report(models.Model):
    advisor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reports_given')
    farmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reports_received')
    title = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    date = models.DateField()
    file = models.FileField(upload_to='reports/')

    def __str__(self):
        return f"{self.title} for {self.farmer.username}"


# Feeding records
class FeedRecord(models.Model):
    farmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    feed_type = models.CharField(max_length=100)
    quantity = models.CharField(max_length=50)
    date = models.DateField()

    def __str__(self):
        return f"{self.feed_type} - {self.farmer.username} ({self.date})"


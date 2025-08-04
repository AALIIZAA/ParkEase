from django.db import models
from django.contrib.auth.models import User

class parkingslot(models.Model):
    slot_number = models.CharField(max_length=10, unique=True)
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('booked', 'Booked'),
        ('occupied', 'Occupied'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='available')
    last_updated = models.DateTimeField(auto_now=True)

    customer_fullname = models.CharField(max_length=100, blank=True, null=True)
    customer_phone = models.CharField(max_length=15, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    vehicle_number = models.CharField(max_length=20, blank=True, null=True)


    def __str__(self):
        return f"{self.slot_number} - {self.status}"

    @property
    def is_booked(self):
        return self.status == 'booked'


class YourModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

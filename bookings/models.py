from django.db import models

from accounts.models import CustomerProfile

from services.models import Service as Services

# Create your models here.
class Booking(models.Model):
    customer = models.ForeignKey(CustomerProfile, on_delete=models.PROTECT, related_name='bookings')
    service = models.ForeignKey(Services, on_delete=models.PROTECT, related_name='bookings')

    booking_date = models.DateField()
    booking_time = models.TimeField()
    proposed_date = models.DateField(blank=True, null=True)
    proposed_time = models.TimeField(blank=True, null=True)

    SERVICE_LOCATION_TYPE = [
        ("CUSTOMER_LOCATION", "CUSTOMER LOCATION"),
        ("PROVIDER_LOCATION", "PROVIDER LOCATION")
    ]
    location_type = models.CharField(max_length=20, choices=SERVICE_LOCATION_TYPE)
    service_location = models.CharField(max_length=100)
    customer_instructions = models.TextField(blank=True)

    STATUS_CHOICES = [
        ("PENDING", "PENDING"),
        ("ACCEPTED", "ACCEPTED"),
        ("REJECTED", "REJECTED"),
        ("RESCHEDULE_REQUESTED", "RESCHEDULE_REQUESTED"),
        ("CANCEL_REQUESTED", "CANCEL_REQUESTED"),
        ("CANCELLED", "CANCELLED"),
        ("COMPLETED", "COMPLETED")
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    customer_cancellation_reason = models.TextField(blank=True)
    provider_cancellation_reason = models.TextField(blank=True)
    booked_price = models.DecimalField(max_digits=10, decimal_places=2)
    booked_pricing_type = models.CharField(max_length=20, choices=Services.PRICING_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Booking {self.id} - {self.customer.user.email} - {self.service.title}"


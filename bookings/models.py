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

    class PROPOSED_BY(models.TextChoices):
        CUSTOMER = "CUSTOMER", "Customer"
        PROVIDER = "PROVIDER", "Provider"

    proposed_by = models.CharField(max_length=20, choices=PROPOSED_BY.choices, blank=True, null=True)

    class SERVICE_LOCATION_TYPE(models.TextChoices):
        CUSTOMER_LOCATION = "CUSTOMER_LOCATION", "Customer Location"
        PROVIDER_LOCATION = "PROVIDER_LOCATION", "Provider Location"

    location_type = models.CharField(max_length=20, choices=SERVICE_LOCATION_TYPE.choices)
    service_location = models.CharField(max_length=100)
    customer_instructions = models.TextField(blank=True, default="")

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected"
        RESCHEDULE_REQUESTED = "RESCHEDULE_REQUESTED", "Reschedule Requested"
        CANCEL_REQUESTED = "CANCEL_REQUESTED", "Cancel Requested"
        CANCELLED = "CANCELLED", "Cancelled"
        COMPLETED = "COMPLETED", "Completed"

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    customer_cancellation_reason = models.TextField(blank=True, default="")
    provider_cancellation_reason = models.TextField(blank=True, default="")
    rejection_reason = models.TextField(blank=True, default="")
    booked_price = models.DecimalField(max_digits=10, decimal_places=2)
    booked_pricing_type = models.CharField(max_length=20, choices=Services.PRICING_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Booking {self.id} - {self.customer.user.email} - {self.service.title}"


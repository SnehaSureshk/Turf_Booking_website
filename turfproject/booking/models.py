from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return self.user.username


class Booking(models.Model):
    PAYMENT_CHOICES = [
        ("Pay at Venue", "Pay at Venue"),
        ("Pay Online", "Pay Online"),
    ]

    STATUS_CHOICES = [
        ("upcoming", "Upcoming"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    CANCELLATION_CHOICES = [
        ("none", "No Request"),
        ("requested", "Requested"),
        ("rejected", "Rejected"),
        ("accepted", "Accepted"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    slot = models.CharField(max_length=20)
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        default="Pay at Venue"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="upcoming"
    )
    cancellation_status = models.CharField(
        max_length=20,
        choices=CANCELLATION_CHOICES,
        default="none"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Automatically mark completed if date is past
        if self.date < timezone.now().date() and self.status == "upcoming":
            self.status = "completed"
        super().save(*args, **kwargs)

    class Meta:
        unique_together = ("date", "slot")

    def __str__(self):
        return f"{self.user.username} - {self.date} - {self.slot}"


# Signal to create Profile automatically
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

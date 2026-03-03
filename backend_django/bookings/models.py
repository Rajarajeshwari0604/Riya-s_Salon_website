from django.db import models

class Booking(models.Model):
    SERVICE_CHOICES = [
        ("Haircut", "Haircut"),
        ("Hair Spa", "Hair Spa"),
        ("Facial", "Facial"),
        ("Cleanup", "Cleanup"),
        ("Bridal Makeup", "Bridal Makeup"),
        ("Party Makeup", "Party Makeup"),
    ]

    name = models.CharField(max_length=80)
    phone = models.CharField(max_length=20)
    service = models.CharField(max_length=40, choices=SERVICE_CHOICES)
    date = models.DateField()
    time = models.TimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["date", "time"], name="unique_slot_date_time")
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.service} on {self.date} {self.time}"
from django.db import models

class Booking(models.Model):
    SERVICE_CHOICES = [
        ("Hair Cut", "Hair Cut"),
        ("Hair Spa", "Hair Spa"),
        ("Hair Coloring", "Hair Coloring"),
        ("Keratin / Smoothening", "Keratin / Smoothening"),
        ("Facial", "Facial"),
        ("Cleanup", "Cleanup"),
        ("Detan", "Detan"),
        ("Threading", "Threading"),
        ("Waxing", "Waxing"),
        ("Manicure", "Manicure"),
        ("Pedicure", "Pedicure"),
        ("Body Massage", "Body Massage"),
        ("Party Makeup", "Party Makeup"),
        ("Bridal Makeup", "Bridal Makeup"),
        ("Mehendi", "Mehendi"),
        ("Packages", "Packages"),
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
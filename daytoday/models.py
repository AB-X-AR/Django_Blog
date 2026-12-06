from django.db.models import CharField, TextField
from django.db import models
from django.conf import settings

# Create your models here.
class Todo(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, blank=True)
    class Status(models.TextChoices):
        INCOMPLETE = "IN", "Incomplete"
        COMPLETE = "CO", "Complete"

    title = models.CharField(max_length=200)
    status = models.CharField(max_length=2, choices = Status.choices, default=Status.INCOMPLETE)



    def __str__(self):
        return f"{self.title} ({self.get_status_display()}) by ({self.user})" 
    
    

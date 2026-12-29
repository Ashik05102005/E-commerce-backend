import uuid
from django.db import models

# Create your models here.
class Category(models.Model):
    id = models.UUIDField(default=uuid.uuid4 , primary_key=True , editable=False)
    name = models.CharField(max_length=100 , unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='categories/' ,blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

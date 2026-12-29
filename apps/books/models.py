
import uuid
from django.db import models
from apps.categories.models import Category


class Book(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    title = models.CharField(max_length=255)

    author = models.CharField(max_length=150)

    description = models.TextField()

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='books'
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    stock = models.PositiveIntegerField(default=0)

    cover_image = models.ImageField(
        upload_to='books/',
        blank=True,
        null=True
    )

    isbn = models.CharField(
        max_length=17,
        unique=True,
        blank=True,
        null=True
    )

    publisher = models.CharField(max_length=150, blank=True)

    published_date = models.DateField(
        blank=True,
        null=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

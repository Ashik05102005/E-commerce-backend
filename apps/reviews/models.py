
import uuid

from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

from apps.books.models import Book

User = get_user_model()


class Review(models.Model):
    id = models.UUIDField(
        default=uuid.uuid4,
        primary_key=True,
        editable=False
    )

    user = models.ForeignKey(
        User,
        related_name='reviews',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    book = models.ForeignKey(
        Book,
        related_name='reviews',
        on_delete=models.PROTECT
    )

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    title = models.CharField(
        max_length=100,
        blank=True
    )

    comment = models.TextField(blank=True)

    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'book'],
                name='unique_review_per_user_book'
            )
        ]

    def __str__(self):
        return f"{self.book.title} - {self.rating}/5"

import uuid

from django.db import models
from django.contrib.auth import get_user_model
from apps.books.models import Book

User = get_user_model()


class Wishlist(models.Model):
    id = models.UUIDField(
        default=uuid.uuid4,
        primary_key=True,
        editable=False
    )

    user = models.OneToOneField(
        User,
        related_name='wishlist',
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email}'s Wishlist"


class WishlistItem(models.Model):
    id = models.UUIDField(
        default=uuid.uuid4,
        primary_key=True,
        editable=False
    )

    wishlist = models.ForeignKey(
        Wishlist,
        related_name='wishlist_items',
        on_delete=models.CASCADE
    )

    book = models.ForeignKey(
        Book,
        related_name='wishlist_items',
        on_delete=models.PROTECT
    )

    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['wishlist', 'book'],
                name='unique_book_per_wishlist'
            )
        ]

    def __str__(self):
        return f"{self.book.title} in Wishlist"
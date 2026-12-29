import uuid

from django.db import models
from django.contrib.auth import get_user_model

from apps.books.models import Book

User = get_user_model()

# Create your models here.
class Cart(models.Model):
    id = models.UUIDField(default=uuid.uuid4 , primary_key=True , editable=False)
    user = models.OneToOneField(User , on_delete=models.CASCADE , related_name='cart' )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class CartItem(models.Model):
    id = models.UUIDField(default=uuid.uuid4 , primary_key=True , editable=False)
    cart = models.ForeignKey(Cart , related_name='cart_items' , on_delete=models.CASCADE)
    book = models.ForeignKey(Book , on_delete=models.PROTECT)
    quantity = models.IntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta :
        constraints = [
            models.UniqueConstraint(
                fields=['cart' , 'book'],
                name = 'unique_book_per_cart'
            )
        ]
    def __str__(self):
        return f"{self.book.title} - {self.quantity}"
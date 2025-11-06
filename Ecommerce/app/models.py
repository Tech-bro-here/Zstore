from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='products/', blank=True, null=True)


class Costumer(models.Model):
    age=models.IntegerField(null=True)
    address=models.CharField(max_length=255)
    phone=models.CharField(max_length=20)
    user=models.ForeignKey(User,on_delete=models.CASCADE,null=True)



# models.py (inside your Cart model)
from decimal import Decimal

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def subtotal(self):
        return Decimal(self.product.price) * self.quantity



class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    date_ordered = models.DateTimeField(auto_now_add=True)
    rating = models.IntegerField(null=True, blank=True)
    # Human-friendly 5-digit order identifier to avoid confusion with DB PK
    display_id = models.CharField(max_length=6, unique=True, blank=True, null=True)

    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"

    def save(self, *args, **kwargs):
        # Lazily generate a random 5-digit numeric ID if not already set
        if not self.display_id:
            import random
            while True:
                # Generate a random 5–6 digit numeric ID
                candidate = str(random.randint(10000, 999999))
                if not Order.objects.filter(display_id=candidate).exists():
                    self.display_id = candidate
                    break
        super().save(*args, **kwargs)
    

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def subtotal(self):
        return self.quantity * self.price

    def __str__(self):
        return f"{self.product.name} ({self.quantity})"


class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    total_stock = models.PositiveIntegerField(default=0)
    sold_stock = models.PositiveIntegerField(default=0)

    @property
    def available_stock(self):
        return self.product.stock
    

    def __str__(self):
        return f"{self.product.name} Inventory"


class UserPurchase(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='purchases', null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    purchased_on = models.DateTimeField(auto_now_add=True)
    

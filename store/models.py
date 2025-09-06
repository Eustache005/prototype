from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.urls import reverse
from django.utils import timezone

# Create your models here.

class Principale(models.Model):
    name = models.CharField(max_length=128)
    
    def __str__(self):
        return f"({self.name})"
    
class Secondaire(models.Model):
    name = models.CharField(max_length=128)
    thumbnail = models.ImageField(upload_to='products', blank=True, null=True)
    principale = models.ForeignKey(Principale, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"({self.name})"
    
class Tertiaire(models.Model):
    name = models.CharField(max_length=128)
    principale = models.ForeignKey(Principale, on_delete=models.CASCADE)
    secondaire = models.ForeignKey(Secondaire, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"({self.name})"
    
class Product(models.Model):
    name = models.CharField(max_length=128)
    principale = models.ForeignKey(Principale, on_delete=models.CASCADE)
    secondaire = models.ForeignKey(Secondaire, on_delete=models.CASCADE)
    tertiaire = models.ForeignKey(Tertiaire, on_delete=models.CASCADE)
    price = models.IntegerField(default=0)
    code = models.IntegerField()
    stock = models.IntegerField(default=1)
    taille = models.CharField(max_length=255, blank=True, null=True)
    thumbnail = models.ImageField(upload_to='products', blank=True, null=True)
    
    def __str__(self):
        return f"({self.name})"

class Order(models.Model):
    cart = models.ForeignKey('Cart', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    total = models.IntegerField(default=0)
    ordered = models.BooleanField(default=False)
    ordered_date = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.product.name}"
    
class Cart(models.Model): 
    
    def delete(self, *args, **kwargs):
        for order in self.orders.all():
            order.ordered = True
            order.ordered_date = timezone.now()
            order.save()
        
        self.orders.clear()
        
class Customer(models.Model):
    name = models.CharField(max_length=255)
    surname = models.CharField(max_length=255)
    telephone = models.CharField(max_length=20)
    cart = models.ForeignKey('Cart', on_delete=models.CASCADE)
    
    def __str__(self):
        return f"({self.name}" 
        super().delete(*args, **kwargs)
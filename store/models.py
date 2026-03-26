from django.db import models

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('Shirt', 'Shirt'),
        ('Pants', 'Pants'),
        ('Shorts', 'Shorts'),
        ('Jacket', 'Jacket'),
        ('Shoes', 'Shoes'),
        ('Caps', 'Caps'),
    ]
    
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Shirt')
    size = models.CharField(max_length=10, default='M') 
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    is_sold = models.BooleanField(default=False) 
    image = models.ImageField(upload_to='products/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.size})"

class Order(models.Model):
    full_name = models.CharField(max_length=100)
    address = models.TextField()
    total_paid = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    # Changed ManyToMany to use 'OrderItem' as the bridge
    items = models.ManyToManyField(Product, through='OrderItem')

    def __str__(self):
        return f"Order {self.id} by {self.full_name}"

# --- NEW MODEL BELOW ---
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2) # Captures price at moment of purchase

    def __str__(self):
        return f"{self.quantity} x {self.product.name} (Order {self.order.id})"
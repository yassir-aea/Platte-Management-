from django.db import models
from django.urls import reverse
from django.db.models import Sum
from django.conf import settings

class Location(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True, verbose_name="Description")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Location"
        verbose_name_plural = "Locations"

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

class Product(models.Model):
    name = models.CharField(max_length=100, verbose_name="Name")
    sku = models.CharField(max_length=100, unique=True, verbose_name="SKU")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Category")
    weight = models.DecimalField(max_digits=10, decimal_places=2, help_text="in Kg", verbose_name="Weight")
    volume = models.DecimalField(max_digits=10, decimal_places=2, help_text="in cubic meters", verbose_name="Volume")

    def __str__(self):
        return f"{self.name} ({self.sku})"

    def get_absolute_url(self):
        return reverse('product_detail', kwargs={'pk': self.pk})

    @property
    def current_stock(self):
        # Calculate stock from pallets that are 'in_stock'
        stock = self.pallet_items.filter(pallet__status='in_stock').aggregate(total=Sum('quantity'))['total']
        return stock or 0

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"

class Pallet(models.Model):
    STATUS_CHOICES = [
        ('in_stock', 'In Stock'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('damaged', 'Damaged'),
    ]
    pallet_number = models.CharField(max_length=100, unique=True, help_text="Unique ID or QR code (e.g., P-0001)", verbose_name="Pallet Number")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_stock', verbose_name="Status")
    current_location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True, related_name='pallets_at_location', verbose_name="Current Location")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    products = models.ManyToManyField('Product', through='PalletItem', related_name='pallets')

    def __str__(self):
        return self.pallet_number

    def get_absolute_url(self):
        return reverse('pallet_detail', kwargs={'pk': self.pk})

    @property
    def total_weight(self):
        """Calculates the total weight of the pallet."""
        return sum(item.product.weight * item.quantity for item in self.pallet_items.all())

    class Meta:
        verbose_name = "Pallet"
        verbose_name_plural = "Pallets"

class ProductionBatch(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='batches', verbose_name="Product")
    batch_number = models.CharField(max_length=100, unique=True, verbose_name="Batch Number")
    production_date = models.DateField(verbose_name="Production Date")
    compressive_strength = models.DecimalField(max_digits=6, decimal_places=2, help_text="in MPa (e.g., 25.50)", verbose_name="Compressive Strength")
    water_absorption = models.DecimalField(max_digits=5, decimal_places=2, help_text="as a percentage (e.g., 8.25)", verbose_name="Water Absorption")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")

    def __str__(self):
        return f"{self.batch_number} ({self.product.name})"

    class Meta:
        verbose_name = "Production Batch"
        verbose_name_plural = "Production Batches"

class PalletItem(models.Model):
    pallet = models.ForeignKey(Pallet, on_delete=models.CASCADE, related_name='pallet_items', verbose_name="Pallet")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='pallet_items', verbose_name="Product")
    quantity = models.PositiveIntegerField(verbose_name="Quantity")
    batch = models.ForeignKey(ProductionBatch, on_delete=models.PROTECT, related_name='pallet_items', verbose_name="Batch")

    class Meta:
        unique_together = ('pallet', 'product', 'batch')
        verbose_name = "Pallet Item"
        verbose_name_plural = "Pallet Items"

    def __str__(self):
        return f"{self.quantity} x {self.product.name} on {self.pallet.pallet_number}"

class PalletMovement(models.Model):
    pallet = models.ForeignKey(Pallet, on_delete=models.CASCADE, related_name='movements', verbose_name="Pallet")
    from_location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, related_name='departures', verbose_name="From Location")
    to_location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, related_name='arrivals', verbose_name="To Location")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="User")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Timestamp")
    notes = models.TextField(blank=True, null=True, help_text="Add any custom event notes, e.g., 'Repackaged due to damage'", verbose_name="Notes")
    photo = models.ImageField(upload_to='pallet_movements/', blank=True, null=True, verbose_name="Photo")

    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Pallet Movement"
        verbose_name_plural = "Pallet Movements"

    def __str__(self):
        return f"Moved {self.pallet} from {self.from_location} to {self.to_location} on {self.timestamp.strftime('%Y-%m-%d')}" 
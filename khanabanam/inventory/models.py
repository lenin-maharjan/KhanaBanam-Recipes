from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError

class InventoryItem(models.Model):
    UNIT_CHOICES = [
        ('g', 'Grams'),
        ('kg', 'Kilograms'),
        ('ml', 'Milliliters'),
        ('l', 'Liters'),
        ('pcs', 'Pieces'),
        ('cups', 'Cups'),
        ('tbsp', 'Tablespoons'),
        ('tsp', 'Teaspoons'),
        ('oz', 'Ounces'),
        ('lbs', 'Pounds'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='inventory_items')
    item_name = models.CharField(max_length=200, help_text="Name of the food item")
    quantity = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        validators=[MinValueValidator(0.01)],
        help_text="Quantity of the item"
    )
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default='g')
    expiration_date = models.DateField(null=True, blank=True, help_text="Expiration date (optional)")
    category = models.CharField(max_length=100, blank=True, help_text="Food category (e.g., vegetables, dairy)")
    notes = models.TextField(blank=True, help_text="Additional notes about the item")
    is_active = models.BooleanField(default=True, help_text="Whether this item is still in inventory")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['expiration_date', 'item_name']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['expiration_date']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return f"{self.item_name} ({self.quantity} {self.unit})"

    def clean(self):
        if self.expiration_date and self.expiration_date < models.DateField.today():
            raise ValidationError('Expiration date cannot be in the past')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        if not self.expiration_date:
            return False
        from datetime import date
        return self.expiration_date < date.today()

    @property
    def is_expiring_soon(self):
        if not self.expiration_date:
            return False
        from datetime import date, timedelta
        return self.expiration_date <= date.today() + timedelta(days=3)

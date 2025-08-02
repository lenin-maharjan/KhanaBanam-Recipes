from django.contrib import admin
from .models import InventoryItem

@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ['item_name', 'user', 'quantity', 'unit', 'category', 'expiration_date', 'is_active', 'is_expired', 'is_expiring_soon']
    list_filter = ['category', 'is_active', 'expiration_date', 'unit']
    search_fields = ['item_name', 'user__username', 'category', 'notes']
    list_editable = ['is_active']
    readonly_fields = ['is_expired', 'is_expiring_soon', 'created_at', 'updated_at']
    date_hierarchy = 'expiration_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'item_name', 'quantity', 'unit', 'category')
        }),
        ('Expiration', {
            'fields': ('expiration_date', 'is_expired', 'is_expiring_soon')
        }),
        ('Additional Info', {
            'fields': ('notes', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
    
    def is_expired(self, obj):
        return obj.is_expired
    is_expired.boolean = True
    is_expired.short_description = 'Expired'
    
    def is_expiring_soon(self, obj):
        return obj.is_expiring_soon
    is_expiring_soon.boolean = True
    is_expiring_soon.short_description = 'Expiring Soon'

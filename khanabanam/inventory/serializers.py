from rest_framework import serializers
from .models import InventoryItem


class InventoryItemSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    is_expired = serializers.BooleanField(read_only=True)
    is_expiring_soon = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = InventoryItem
        fields = [
            'id', 'user', 'item_name', 'quantity', 'unit', 'expiration_date',
            'category', 'notes', 'is_active', 'is_expired', 'is_expiring_soon',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError('Quantity must be greater than 0')
        return value
    
    def validate_expiration_date(self, value):
        if value:
            from datetime import date
            if value < date.today():
                raise serializers.ValidationError('Expiration date cannot be in the past')
        return value
    
    def validate_item_name(self, value):
        if not value.strip():
            raise serializers.ValidationError('Item name cannot be empty')
        return value.strip()


class InventoryItemCreateSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = InventoryItem
        fields = [
            'id', 'user', 'item_name', 'quantity', 'unit', 'expiration_date',
            'category', 'notes', 'is_active'
        ]
        read_only_fields = ['id', 'user']
    
    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError('Quantity must be greater than 0')
        return value
    
    def validate_expiration_date(self, value):
        if value:
            from datetime import date
            if value < date.today():
                raise serializers.ValidationError('Expiration date cannot be in the past')
        return value
    
    def validate_item_name(self, value):
        if not value.strip():
            raise serializers.ValidationError('Item name cannot be empty')
        return value.strip()


class InventoryCategorySerializer(serializers.Serializer):
    category = serializers.CharField()
    item_count = serializers.IntegerField()
    total_quantity = serializers.DecimalField(max_digits=10, decimal_places=2)


class InventorySearchSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=200, required=False)
    category = serializers.CharField(max_length=100, required=False)
    is_active = serializers.BooleanField(required=False)
    is_expired = serializers.BooleanField(required=False)
    is_expiring_soon = serializers.BooleanField(required=False)
    limit = serializers.IntegerField(min_value=1, max_value=100, default=20)


class InventoryStatisticsSerializer(serializers.Serializer):
    total_items = serializers.IntegerField()
    active_items = serializers.IntegerField()
    expired_items = serializers.IntegerField()
    expiring_soon_items = serializers.IntegerField()
    categories_count = serializers.IntegerField()
    total_value_estimate = serializers.DecimalField(max_digits=10, decimal_places=2)
    items_by_category = InventoryCategorySerializer(many=True)
    recent_additions = InventoryItemSerializer(many=True)


class ExpiringItemsSerializer(serializers.Serializer):
    expired_items = InventoryItemSerializer(many=True)
    expiring_soon_items = InventoryItemSerializer(many=True)
    total_expired = serializers.IntegerField()
    total_expiring_soon = serializers.IntegerField()


class InventoryExportSerializer(serializers.Serializer):
    format = serializers.ChoiceField(choices=['csv', 'json', 'xlsx'], default='csv')
    include_expired = serializers.BooleanField(default=False)
    include_inactive = serializers.BooleanField(default=False)
    category_filter = serializers.CharField(required=False) 
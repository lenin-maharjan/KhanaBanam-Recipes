from rest_framework import generics, status, viewsets, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta
import logging

from .models import InventoryItem
from .serializers import (
    InventoryItemSerializer, InventoryItemCreateSerializer,
    InventoryCategorySerializer, InventorySearchSerializer,
    InventoryStatisticsSerializer, ExpiringItemsSerializer,
    InventoryExportSerializer
)

logger = logging.getLogger(__name__)


class InventoryItemViewSet(viewsets.ModelViewSet):
    """ViewSet for inventory items"""
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_active', 'unit']
    search_fields = ['item_name', 'category', 'notes']
    ordering_fields = ['item_name', 'expiration_date', 'created_at', 'updated_at']
    ordering = ['expiration_date', 'item_name']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return InventoryItem.objects.none()
        return InventoryItem.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return InventoryItemCreateSerializer
        return InventoryItemSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
        logger.info(f"Inventory item created: {serializer.instance.item_name} by user {self.request.user.email}")
    
    def perform_update(self, serializer):
        serializer.save()
        logger.info(f"Inventory item updated: {serializer.instance.item_name} by user {self.request.user.email}")
    
    def perform_destroy(self, instance):
        item_name = instance.item_name
        instance.delete()
        logger.info(f"Inventory item deleted: {item_name} by user {self.request.user.email}")
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active inventory items"""
        try:
            active_items = self.get_queryset().filter(is_active=True)
            serializer = self.get_serializer(active_items, many=True)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving active inventory items: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving active inventory items',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def expired(self, request):
        """Get expired inventory items"""
        try:
            expired_items = self.get_queryset().filter(is_expired=True)
            serializer = self.get_serializer(expired_items, many=True)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving expired inventory items: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving expired inventory items',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def expiring_soon(self, request):
        """Get items expiring soon"""
        try:
            expiring_items = self.get_queryset().filter(is_expiring_soon=True, is_expired=False)
            serializer = self.get_serializer(expiring_items, many=True)
            return Response({
                'status': 'success',
                'data': serializer.data
            })
        except Exception as e:
            logger.error(f"Error retrieving expiring inventory items: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving expiring inventory items',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class InventoryCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for inventory categories"""
    serializer_class = InventoryCategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['category', 'item_count']
    ordering = ['category']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return InventoryItem.objects.none()
        # This is a custom queryset that aggregates category data
        categories = InventoryItem.objects.filter(
            user=self.request.user,
            is_active=True
        ).values('category').annotate(
            item_count=Count('id'),
            total_quantity=Sum('quantity')
        ).filter(item_count__gt=0)
        
        return categories


class ExpiringItemsView(generics.GenericAPIView):
    """Get expiring and expired items"""
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            queryset = InventoryItem.objects.filter(user=request.user)
            
            expired_items = queryset.filter(is_expired=True)
            expiring_soon_items = queryset.filter(is_expiring_soon=True, is_expired=False)
            
            data = {
                'expired_items': InventoryItemSerializer(expired_items, many=True).data,
                'expiring_soon_items': InventoryItemSerializer(expiring_soon_items, many=True).data,
                'total_expired': expired_items.count(),
                'total_expiring_soon': expiring_soon_items.count()
            }
            
            return Response({
                'status': 'success',
                'data': data
            })
            
        except Exception as e:
            logger.error(f"Error retrieving expiring items: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving expiring items',
                'code': 'RETRIEVE_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class InventoryStatisticsView(generics.GenericAPIView):
    """Get inventory statistics"""
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            queryset = InventoryItem.objects.filter(user=request.user)
            
            # Basic statistics
            total_items = queryset.count()
            active_items = queryset.filter(is_active=True).count()
            expired_items = queryset.filter(is_expired=True).count()
            expiring_soon_items = queryset.filter(is_expiring_soon=True, is_expired=False).count()
            
            # Categories count
            categories_count = queryset.values('category').distinct().count()
            
            # Items by category
            items_by_category = queryset.filter(
                is_active=True
            ).values('category').annotate(
                item_count=Count('id'),
                total_quantity=Sum('quantity')
            ).filter(item_count__gt=0)
            
            # Recent additions (last 10 items)
            recent_additions = queryset.order_by('-created_at')[:10]
            
            # Estimate total value (placeholder - in real app you'd have price data)
            total_value_estimate = 0.00  # This would be calculated based on item prices
            
            statistics_data = {
                'total_items': total_items,
                'active_items': active_items,
                'expired_items': expired_items,
                'expiring_soon_items': expiring_soon_items,
                'categories_count': categories_count,
                'total_value_estimate': total_value_estimate,
                'items_by_category': InventoryCategorySerializer(items_by_category, many=True).data,
                'recent_additions': InventoryItemSerializer(recent_additions, many=True).data
            }
            
            return Response({
                'status': 'success',
                'data': statistics_data
            })
            
        except Exception as e:
            logger.error(f"Error retrieving inventory statistics: {e}")
            return Response({
                'status': 'error',
                'error': 'Error retrieving inventory statistics',
                'code': 'STATISTICS_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class InventorySearchView(generics.GenericAPIView):
    """Search inventory items"""
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            serializer = InventorySearchSerializer(data=request.query_params)
            serializer.is_valid(raise_exception=True)
            
            queryset = InventoryItem.objects.filter(user=request.user)
            
            # Apply search filters
            query = serializer.validated_data.get('query')
            category = serializer.validated_data.get('category')
            is_active = serializer.validated_data.get('is_active')
            is_expired = serializer.validated_data.get('is_expired')
            is_expiring_soon = serializer.validated_data.get('is_expiring_soon')
            limit = serializer.validated_data.get('limit', 20)
            
            if query:
                queryset = queryset.filter(
                    Q(item_name__icontains=query) |
                    Q(category__icontains=query) |
                    Q(notes__icontains=query)
                )
            
            if category:
                queryset = queryset.filter(category__icontains=category)
            
            if is_active is not None:
                queryset = queryset.filter(is_active=is_active)
            
            if is_expired:
                queryset = queryset.filter(is_expired=True)
            
            if is_expiring_soon:
                queryset = queryset.filter(is_expiring_soon=True, is_expired=False)
            
            # Apply limit and ordering
            items = queryset.order_by('expiration_date', 'item_name')[:limit]
            
            return Response({
                'status': 'success',
                'data': {
                    'items': InventoryItemSerializer(items, many=True).data,
                    'total_found': items.count(),
                    'search_params': serializer.validated_data
                }
            })
            
        except ValidationError as e:
            logger.error(f"Validation error searching inventory: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error searching inventory: {e}")
            return Response({
                'status': 'error',
                'error': 'Error searching inventory',
                'code': 'SEARCH_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class InventoryExportView(generics.GenericAPIView):
    """Export inventory data"""
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            serializer = InventoryExportSerializer(data=request.query_params)
            serializer.is_valid(raise_exception=True)
            
            queryset = InventoryItem.objects.filter(user=request.user)
            
            # Apply export filters
            include_expired = serializer.validated_data.get('include_expired', False)
            include_inactive = serializer.validated_data.get('include_inactive', False)
            category_filter = serializer.validated_data.get('category_filter')
            export_format = serializer.validated_data.get('format', 'csv')
            
            if not include_expired:
                queryset = queryset.filter(is_expired=False)
            
            if not include_inactive:
                queryset = queryset.filter(is_active=True)
            
            if category_filter:
                queryset = queryset.filter(category__icontains=category_filter)
            
            # For now, return JSON format
            # In a real implementation, you would generate CSV/Excel files
            items = queryset.order_by('category', 'item_name')
            
            export_data = {
                'export_info': {
                    'format': export_format,
                    'total_items': items.count(),
                    'exported_at': timezone.now().isoformat(),
                    'filters_applied': serializer.validated_data
                },
                'items': InventoryItemSerializer(items, many=True).data
            }
            
            logger.info(f"Inventory exported by user {request.user.email}: {items.count()} items")
            
            return Response({
                'status': 'success',
                'message': f'Inventory exported successfully ({items.count()} items)',
                'data': export_data
            })
            
        except ValidationError as e:
            logger.error(f"Validation error exporting inventory: {e}")
            return Response({
                'status': 'error',
                'error': str(e),
                'code': 'VALIDATION_ERROR'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error exporting inventory: {e}")
            return Response({
                'status': 'error',
                'error': 'Error exporting inventory',
                'code': 'EXPORT_ERROR'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'items', views.InventoryItemViewSet, basename='inventory-item')
router.register(r'categories', views.InventoryCategoryViewSet, basename='inventory-category')

urlpatterns = [
    # Inventory management endpoints
    path('expiring/', views.ExpiringItemsView.as_view(), name='expiring-items'),
    path('statistics/', views.InventoryStatisticsView.as_view(), name='inventory-statistics'),
    path('search/', views.InventorySearchView.as_view(), name='inventory-search'),
    path('export/', views.InventoryExportView.as_view(), name='inventory-export'),
    
    # Include router URLs
    path('', include(router.urls)),
] 
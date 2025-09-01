from django.urls import path
from .views import (
    HomeView,
    ProductListView, ProductDetailView, ProductCreateView, ProductUpdateView, ProductDeleteView,
    PalletListView, PalletDetailView, PalletCreateView, PalletMovementCreateView, PalletItemCreateView,
    LocationListView, LocationCreateView, MovementHistoryView, ProductionBatchListView,
    CategoryListView, PalletUpdateView, PalletPassportPDFView, PalletQRCodeView,
    ProductionBatchCreateView, ProductionBatchUpdateView,
)

urlpatterns = [
    path('', HomeView.as_view(), name='home'),

    # Product URLs
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/new/', ProductCreateView.as_view(), name='product_create'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('products/<int:pk>/edit/', ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/delete/', ProductDeleteView.as_view(), name='product_delete'),
    
    # Pallet URLs
    path('pallets/', PalletListView.as_view(), name='pallet_list'),
    path('pallets/new/', PalletCreateView.as_view(), name='pallet_create'),
    path('pallets/<int:pk>/', PalletDetailView.as_view(), name='pallet_detail'),
    path('pallets/<int:pk>/edit/', PalletUpdateView.as_view(), name='pallet_update'),
    path('pallets/<int:pk>/move/', PalletMovementCreateView.as_view(), name='pallet_move'),
    path('pallets/<int:pk>/add_items/', PalletItemCreateView.as_view(), name='pallet_add_items'),
    path('pallets/<int:pk>/passport/', PalletPassportPDFView.as_view(), name='pallet_passport'),
    path('pallets/<int:pk>/qr/', PalletQRCodeView.as_view(), name='pallet_qr_code'),

    # Category URLs
    path('categories/', CategoryListView.as_view(), name='category_list'),

    # Location URLs
    path('locations/', LocationListView.as_view(), name='location_list'),
    path('locations/new/', LocationCreateView.as_view(), name='location_create'),

    # Batch (Quality Control) URLs
    path('batches/', ProductionBatchListView.as_view(), name='batch_list'),
    path('batches/new/', ProductionBatchCreateView.as_view(), name='batch_create'),
    path('batches/<int:pk>/edit/', ProductionBatchUpdateView.as_view(), name='batch_update'),

    # Movement History URL
    path('history/', MovementHistoryView.as_view(), name='movement_history'),
] 
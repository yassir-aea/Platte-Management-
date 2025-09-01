from django.contrib import admin
from .models import Product, Pallet, PalletItem, PalletMovement, Category, Location

class PalletItemInline(admin.TabularInline):
    model = PalletItem
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'category', 'current_stock')
    list_filter = ('category',)
    search_fields = ('name', 'sku')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ('name',)

@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):
    list_display = ('pallet_number', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('pallet_number',)
    inlines = [PalletItemInline]

@admin.register(PalletMovement)
class PalletMovementAdmin(admin.ModelAdmin):
    list_display = ('pallet', 'from_location', 'to_location', 'user', 'timestamp')
    search_fields = ('pallet__pallet_number', 'user__username')

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    search_fields = ('name',)

admin.site.register(PalletItem) 
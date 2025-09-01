from django import forms
from .models import Location, Category, Product, Pallet, PalletMovement, PalletItem, ProductionBatch
from django.forms import inlineformset_factory

class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Warehouse A'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'e.g., Main storage area for finished goods'}),
        }

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        labels = {
            'name': "Category Name",
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Red Bricks'}),
        }

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'sku', 'category', 'weight', 'volume']
        labels = {
            'name': "Product Name",
            'weight': "Weight (Kg)",
            'volume': "Volume (m³)",
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'sku': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control'}),
            'volume': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class PalletForm(forms.ModelForm):
    class Meta:
        model = Pallet
        fields = ['pallet_number', 'status', 'current_location']
        widgets = {
            'pallet_number': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'current_location': forms.Select(attrs={'class': 'form-control'}),
        }

class PalletMovementForm(forms.ModelForm):
    class Meta:
        model = PalletMovement
        fields = ['to_location', 'notes', 'photo']
        widgets = {
            'to_location': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': "e.g., Repackaged due to damage"}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

class PalletItemForm(forms.ModelForm):
    class Meta:
        model = PalletItem
        fields = ['product', 'quantity', 'batch']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'batch': forms.Select(attrs={'class': 'form-select'}),
        }

PalletItemFormSet = inlineformset_factory(
    Pallet, 
    PalletItem, 
    form=PalletItemForm,
    extra=1, 
    can_delete=True,
    fk_name='pallet'
)

class ProductionBatchForm(forms.ModelForm):
    class Meta:
        model = ProductionBatch
        fields = ['product', 'batch_number', 'production_date', 'compressive_strength', 'water_absorption', 'notes']
        labels = {
            'compressive_strength': "Compressive Strength (MPa)",
            'water_absorption': "Water Absorption (%)",
        }
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'batch_number': forms.TextInput(attrs={'class': 'form-control'}),
            'production_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'compressive_strength': forms.NumberInput(attrs={'class': 'form-control'}),
            'water_absorption': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

class InventoryScanForm(forms.Form):
    location = forms.ModelChoiceField(
        queryset=Location.objects.all(),
        label="Select Location for Inventory Count",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'location-select'})
    )
    scanned_pallets = forms.CharField(
        widget=forms.HiddenInput(),
        required=False
    ) 
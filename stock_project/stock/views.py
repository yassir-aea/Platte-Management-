from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.db import transaction
from django.db.models import Count, Sum, Q
from django.db import models
from django.utils import timezone
from datetime import timedelta

from .models import Product, Pallet, PalletMovement, Category, Location, ProductionBatch
from .forms import ProductForm, PalletForm, PalletMovementForm, PalletItemFormSet, LocationForm, ProductionBatchForm

import qrcode
import base64
from io import BytesIO

class HomeView(TemplateView):
    template_name = 'stock/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Key Metrics
        context['total_pallets'] = Pallet.objects.count()
        context['pallets_in_stock'] = Pallet.objects.filter(status='in_stock').count()
        context['pallets_in_transit'] = Pallet.objects.filter(status='in_transit').count()
        context['total_locations'] = Location.objects.count()

        # Pallets by Status Chart
        status_data = Pallet.objects.values('status').annotate(count=Count('status'))
        status_display_map = dict(Pallet.STATUS_CHOICES)
        context['status_counts'] = {status_display_map.get(item['status'], item['status']): item['count'] for item in status_data}

        # Stock per Category Chart
        category_stock = Category.objects.annotate(
            total_stock=Sum('product__pallet_items__quantity', filter=Q(product__pallet_items__pallet__status='in_stock'))
        ).filter(total_stock__gt=0).order_by('-total_stock')
        context['category_stocks'] = {c.name: c.total_stock for c in category_stock}

        # Movement Activity Chart (Last 30 days)
        thirty_days_ago = timezone.now().date() - timedelta(days=30)
        movement_data = PalletMovement.objects.filter(timestamp__date__gte=thirty_days_ago) \
            .values(day=models.functions.TruncDay('timestamp')) \
            .annotate(count=Count('id')) \
            .order_by('day')
        
        # Create a dictionary of all dates in the last 30 days initialized to 0
        date_range = { (thirty_days_ago + timedelta(days=i)).strftime('%b %d'): 0 for i in range(31) }
        # Update with actual counts
        for movement in movement_data:
            date_range[movement['day'].strftime('%b %d')] = movement['count']
        
        context['movement_activity'] = date_range

        # Recent Movements List
        context['recent_movements'] = PalletMovement.objects.select_related('pallet', 'from_location', 'to_location').all()[:5]

        # Top 5 Products in Stock List
        top_products = Product.objects.annotate(
            stock_count=Sum('pallet_items__quantity', filter=Q(pallet_items__pallet__status='in_stock'))
        ).filter(stock_count__gt=0).order_by('-stock_count')[:5]
        context['top_products'] = {p.name: p.stock_count for p in top_products}

        context['pallet_status_choices'] = Pallet.STATUS_CHOICES
        
        return context

# Product Views
class ProductListView(ListView):
    model = Product
    template_name = 'stock/product_list.html'
    context_object_name = 'products'

class ProductDetailView(DetailView):
    model = Product
    template_name = 'stock/product_detail.html'

class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'stock/product_form.html'
    success_url = reverse_lazy('product_list')

class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'stock/product_form.html'
    success_url = reverse_lazy('product_list')

class ProductDeleteView(DeleteView):
    model = Product
    template_name = 'stock/product_confirm_delete.html'
    success_url = reverse_lazy('product_list')

# Category Views
class CategoryListView(ListView):
    model = Category
    template_name = 'stock/category_list.html'
    context_object_name = 'categories'

# Location Views
class LocationListView(ListView):
    model = Location
    template_name = 'stock/location_list.html'
    context_object_name = 'locations'

class LocationCreateView(CreateView):
    model = Location
    form_class = LocationForm
    template_name = 'stock/location_form.html'
    success_url = reverse_lazy('location_list')

# Production Batch Views
class ProductionBatchListView(ListView):
    model = ProductionBatch
    template_name = 'stock/batch_list.html'
    context_object_name = 'batches'
    ordering = ['-production_date']
    paginate_by = 15

class ProductionBatchCreateView(CreateView):
    model = ProductionBatch
    form_class = ProductionBatchForm
    template_name = 'stock/batch_form.html'
    success_url = reverse_lazy('batch_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Production Batch'
        return context

class ProductionBatchUpdateView(UpdateView):
    model = ProductionBatch
    form_class = ProductionBatchForm
    template_name = 'stock/batch_form.html'
    success_url = reverse_lazy('batch_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Update Production Batch'
        return context

# Movement History View
class MovementHistoryView(ListView):
    model = PalletMovement
    template_name = 'stock/movement_history.html'
    context_object_name = 'movements'
    ordering = ['-timestamp']
    paginate_by = 20

# Pallet Views
class PalletListView(ListView):
    model = Pallet
    template_name = 'stock/pallet_list.html'
    context_object_name = 'pallets'

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        product_id = self.request.GET.get('product')
        if status:
            queryset = queryset.filter(status=status)
        if product_id:
            queryset = queryset.filter(products__id=product_id)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['products'] = Product.objects.all()
        return context

class PalletDetailView(DetailView):
    model = Pallet
    template_name = 'stock/pallet_detail.html'

class PalletQRCodeView(View):
    def get(self, request, *args, **kwargs):
        pallet = get_object_or_404(Pallet, pk=self.kwargs['pk'])
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        
        qr_url = request.build_absolute_uri(reverse_lazy('pallet_detail', kwargs={'pk': pallet.pk}))
        qr.add_data(qr_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        
        response = HttpResponse(buffered.getvalue(), content_type="image/png")
        
        if 'download' in request.GET:
            response['Content-Disposition'] = f'attachment; filename="pallet_{pallet.pallet_number}_qr.png"'
            
        return response

class PalletUpdateView(UpdateView):
    model = Pallet
    form_class = PalletForm
    template_name = 'stock/pallet_form.html'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['formset'] = PalletItemFormSet(self.request.POST, instance=self.object, prefix='pallet_items')
        else:
            data['formset'] = PalletItemFormSet(instance=self.object, prefix='pallet_items')
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        with transaction.atomic():
            self.object = form.save()
            if formset.is_valid():
                formset.instance = self.object
                formset.save()
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('pallet_detail', kwargs={'pk': self.object.pk})

class PalletCreateView(CreateView):
    model = Pallet
    form_class = PalletForm
    template_name = 'stock/pallet_form.html'
    
    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['formset'] = PalletItemFormSet(self.request.POST, prefix='pallet_items')
        else:
            data['formset'] = PalletItemFormSet(prefix='pallet_items')
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        with transaction.atomic():
            # Create the pallet object but don't save to DB yet
            self.object = form.save(commit=False)
            
            # Get or create the 'Origin' location
            origin_location, created = Location.objects.get_or_create(name='Origine')
            self.object.current_location = origin_location
            self.object.save() # Now save the pallet

            if formset.is_valid():
                formset.instance = self.object
                formset.save()

            # Create the initial movement history
            PalletMovement.objects.create(
                pallet=self.object,
                from_location=None,
                to_location=origin_location,
                user=self.request.user if self.request.user.is_authenticated else None,
                notes="Palette créée et placée à l'origine."
            )

        # We can't call super().form_valid(form) as it would try to save the object again
        # Instead, we redirect to the success_url manually.
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse_lazy('pallet_detail', kwargs={'pk': self.object.pk})

class PalletPassportPDFView(DetailView):
    model = Pallet
    template_name = "stock/pallet_passport.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Add QR code to context
        qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=4, border=4)
        qr_url = self.request.build_absolute_uri(self.object.get_absolute_url())
        qr.add_data(qr_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        
        context['qr_code_b64'] = img_str
        return context

class PalletMovementCreateView(CreateView):
    model = PalletMovement
    form_class = PalletMovementForm
    template_name = 'stock/palletmovement_form.html'

    def form_valid(self, form):
        pallet = get_object_or_404(Pallet, pk=self.kwargs['pk'])
        form.instance.pallet = pallet
        # Update pallet status based on movement
        if form.cleaned_data['to_location'].name.lower() != 'internal':
             pallet.status = 'in_transit'
        pallet.save()
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('pallet_detail', kwargs={'pk': self.kwargs['pk']})

# This is a simple view to add items to an existing pallet
# A more complex implementation could use a dedicated page or HTMX
class PalletItemCreateView(CreateView):
    model = Pallet
    form_class = PalletForm # Not used directly, but required by CreateView
    template_name = 'stock/pallet_add_items_form.html'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        pallet = get_object_or_404(Pallet, pk=self.kwargs['pk'])
        if self.request.POST:
            data['formset'] = PalletItemFormSet(self.request.POST, instance=pallet, prefix='items')
        else:
            data['formset'] = PalletItemFormSet(instance=pallet, prefix='items')
        data['pallet'] = pallet
        return data

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        pallet = get_object_or_404(Pallet, pk=self.kwargs['pk'])
        formset = PalletItemFormSet(request.POST, instance=pallet, prefix='items')

        if formset.is_valid():
            formset.save()
            return redirect(self.get_success_url())
        else:
            return self.render_to_response(self.get_context_data(form=None, formset=formset))

    def get_success_url(self):
        return reverse_lazy('pallet_detail', kwargs={'pk': self.kwargs['pk']}) 
import django_filters
from .models import PalletMovement, Pallet
from django.contrib.auth.models import User

class MovementFilter(django_filters.FilterSet):
    pallet__pallet_number = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Pallet Number'
    )
    user = django_filters.ModelChoiceFilter(
        queryset=User.objects.all(),
        label='User'
    )
    start_date = django_filters.DateFilter(
        field_name='timestamp',
        lookup_expr='gte',
        label='From Date'
    )
    end_date = django_filters.DateFilter(
        field_name='timestamp',
        lookup_expr='lte',
        label='To Date'
    )

    class Meta:
        model = PalletMovement
        fields = ['pallet__pallet_number', 'user', 'start_date', 'end_date'] 
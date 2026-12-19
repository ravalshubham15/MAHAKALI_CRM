
from django.contrib import admin
from .models import Material, StockMovement


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'hsn_sac',
        'unit',
        'rate',
        'gst_rate',
        'opening_stock',
        'show_current_stock',
    )

    search_fields = ('name', 'hsn_sac')
    list_filter = ('unit',)

    @admin.display(description='Available Stock')
    def show_current_stock(self, obj):
        return f"{obj.current_stock} {obj.unit}"


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        'material',
        'movement_type',
        'quantity',
        'movement_date',
        'created_at',
    )

    list_filter = ('movement_type', 'movement_date')
    search_fields = ('material__name', 'notes')
    readonly_fields = ('created_at',)

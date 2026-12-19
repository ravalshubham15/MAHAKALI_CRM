
from decimal import Decimal, InvalidOperation

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.http import HttpResponse
from django.utils import timezone
from django.utils.dateparse import parse_date

from .models import Material, StockMovement


# =====================================
# MATERIAL MANAGEMENT
# =====================================

@login_required
def stock_list(request):
    materials = Material.objects.all().order_by('name')

    low_stock_count = sum(
        1 for material in materials
        if material.current_stock <= material.minimum_stock
        and material.minimum_stock > 0
    )

    return render(request, 'stock/stock_list.html', {
        'materials': materials,
        'low_stock_count': low_stock_count,
    })


@login_required
def add_material(request):
    errors = []

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        hsn_sac = request.POST.get('hsn_sac', '').strip()
        unit = request.POST.get('unit', 'KG')

        try:
            rate = Decimal(request.POST.get('rate', '0'))
            if not rate.is_finite() or rate < 0:
                errors.append('Rate cannot be negative.')
        except (InvalidOperation, TypeError, ValueError):
            rate = Decimal('0')
            errors.append('Please enter a valid rate.')

        try:
            gst_rate = Decimal(request.POST.get('gst_rate', '18'))
            if not gst_rate.is_finite() or gst_rate < 0 or gst_rate > 100:
                errors.append('GST must be between 0 and 100.')
        except (InvalidOperation, TypeError, ValueError):
            gst_rate = Decimal('18')
            errors.append('Please enter a valid GST rate.')

        try:
            opening_stock = Decimal(
                request.POST.get('opening_stock', '0')
            )
            if not opening_stock.is_finite() or opening_stock < 0:
                errors.append('Opening stock cannot be negative.')
        except (InvalidOperation, TypeError, ValueError):
            opening_stock = Decimal('0')
            errors.append('Please enter a valid opening stock.')

        try:
            minimum_stock = Decimal(
                request.POST.get('minimum_stock', '0')
            )
            if not minimum_stock.is_finite() or minimum_stock < 0:
                errors.append('Minimum stock cannot be negative.')
        except (InvalidOperation, TypeError, ValueError):
            minimum_stock = Decimal('0')
            errors.append('Please enter a valid minimum stock.')

        valid_units = [choice[0] for choice in Material.UNIT_CHOICES]

        if not name:
            errors.append('Material name is required.')

        if unit not in valid_units:
            errors.append('Please select a valid unit.')

        if name and Material.objects.filter(
            name__iexact=name
        ).exists():
            errors.append('Material with this name already exists.')

        if not errors:
            Material.objects.create(
                name=name,
                hsn_sac=hsn_sac,
                unit=unit,
                rate=rate,
                gst_rate=gst_rate,
                opening_stock=opening_stock,
                minimum_stock=minimum_stock,
            )

            return redirect('stock:list')

    return render(request, 'stock/material_form.html', {
        'material': None,
        'errors': errors,
        'page_title': 'Add New Material',
        'button_text': 'Save Material',
    })


@login_required
def edit_material(request, pk):
    material = get_object_or_404(Material, pk=pk)
    errors = []

    # Opening stock lock after stock movement history exists.
    opening_stock_locked = material.stock_movements.exists()

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        hsn_sac = request.POST.get('hsn_sac', '').strip()
        unit = request.POST.get('unit', 'KG')

        try:
            rate = Decimal(request.POST.get('rate', '0'))
            if not rate.is_finite() or rate < 0:
                errors.append('Rate cannot be negative.')
        except (InvalidOperation, TypeError, ValueError):
            rate = Decimal('0')
            errors.append('Please enter a valid rate.')

        try:
            gst_rate = Decimal(request.POST.get('gst_rate', '18'))
            if not gst_rate.is_finite() or gst_rate < 0 or gst_rate > 100:
                errors.append('GST must be between 0 and 100.')
        except (InvalidOperation, TypeError, ValueError):
            gst_rate = Decimal('18')
            errors.append('Please enter a valid GST rate.')

        if opening_stock_locked:
            opening_stock = material.opening_stock
        else:
            try:
                opening_stock = Decimal(
                    request.POST.get('opening_stock', '0')
                )
                if not opening_stock.is_finite() or opening_stock < 0:
                    errors.append('Opening stock cannot be negative.')
            except (InvalidOperation, TypeError, ValueError):
                opening_stock = Decimal('0')
                errors.append('Please enter a valid opening stock.')

        try:
            minimum_stock = Decimal(
                request.POST.get('minimum_stock', '0')
            )
            if not minimum_stock.is_finite() or minimum_stock < 0:
                errors.append('Minimum stock cannot be negative.')
        except (InvalidOperation, TypeError, ValueError):
            minimum_stock = Decimal('0')
            errors.append('Please enter a valid minimum stock.')

        valid_units = [choice[0] for choice in Material.UNIT_CHOICES]

        if not name:
            errors.append('Material name is required.')

        if unit not in valid_units:
            errors.append('Please select a valid unit.')

        if name and Material.objects.filter(
            name__iexact=name
        ).exclude(pk=material.pk).exists():
            errors.append('Another material with this name already exists.')

        if not errors:
            material.name = name
            material.hsn_sac = hsn_sac
            material.unit = unit
            material.rate = rate
            material.gst_rate = gst_rate
            material.opening_stock = opening_stock
            material.minimum_stock = minimum_stock

            material.save()

            return redirect('stock:list')

    return render(request, 'stock/material_form.html', {
        'material': material,
        'errors': errors,
        'page_title': 'Edit Material',
        'button_text': 'Update Material',
        'opening_stock_locked': opening_stock_locked,
    })


@login_required
def delete_material(request, pk):
    material = get_object_or_404(Material, pk=pk)

    if request.method == 'POST':
        try:
            material.delete()
            return redirect('stock:list')

        except ProtectedError:
            return render(request, 'stock/material_delete.html', {
                'material': material,
                'error': (
                    'This material cannot be deleted because it is '
                    'linked to stock history or invoice records.'
                ),
            })

    return render(request, 'stock/material_delete.html', {
        'material': material,
        'error': None,
    })


# =====================================
# STOCK IN / STOCK OUT
# =====================================

@login_required
def stock_movement(request, movement_type):

    if movement_type not in ['IN', 'OUT']:
        return HttpResponse('Invalid stock movement.', status=400)

    materials = Material.objects.all().order_by('name')
    errors = []

    if request.method == 'POST':

        material_id = request.POST.get('material')
        quantity_value = request.POST.get('quantity')
        movement_date_value = request.POST.get('movement_date')
        notes = request.POST.get('notes', '').strip()

        material = None
        quantity = None

        try:
            material = Material.objects.get(pk=material_id)
        except (Material.DoesNotExist, ValueError, TypeError):
            errors.append('Please select a valid material.')

        try:
            quantity = Decimal(quantity_value)

            if not quantity.is_finite() or quantity <= 0:
                errors.append('Quantity must be greater than zero.')

        except (InvalidOperation, TypeError, ValueError):
            errors.append('Please enter a valid quantity.')

        movement_date = (
            parse_date(movement_date_value)
            if movement_date_value
            else timezone.localdate()
        )

        if not movement_date:
            errors.append('Please enter a valid date.')

        if (
            material
            and quantity
            and quantity > 0
            and movement_date
            and not errors
        ):

            with transaction.atomic():

                material = Material.objects.select_for_update().get(
                    pk=material.pk
                )

                if (
                    movement_type == 'OUT'
                    and quantity > material.current_stock
                ):
                    errors.append(
                        f'Insufficient stock. Available stock: '
                        f'{material.current_stock} {material.unit}.'
                    )

                else:
                    StockMovement.objects.create(
                        material=material,
                        movement_type=movement_type,
                        quantity=quantity,
                        movement_date=movement_date,
                        notes=notes
                    )

                    return redirect('stock:list')

    return render(request, 'stock/stock_movement_form.html', {
        'materials': materials,
        'movement_type': movement_type,
        'errors': errors,
        'today': timezone.localdate(),
    })


# =====================================
# STOCK HISTORY
# =====================================

@login_required
def stock_history(request):

    movements = StockMovement.objects.select_related(
        'material'
    ).all().order_by('-movement_date', '-id')

    return render(request, 'stock/stock_history.html', {
        'movements': movements,
    })

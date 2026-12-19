
from datetime import datetime, time, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .models import Reminder
from .forms import ReminderForm


@login_required
def reminder_list(request):
    today = timezone.localdate()

    today_start = timezone.make_aware(
        datetime.combine(today, time.min)
    )

    tomorrow_start = timezone.make_aware(
        datetime.combine(today + timedelta(days=1), time.min)
    )

    pending = Reminder.objects.select_related('customer').filter(
        status='Pending'
    )

    overdue_reminders = pending.filter(
        reminder_date__lt=today_start
    )

    today_reminders = pending.filter(
        reminder_date__gte=today_start,
        reminder_date__lt=tomorrow_start
    )

    upcoming_reminders = pending.filter(
        reminder_date__gte=tomorrow_start
    )

    reminders = Reminder.objects.select_related(
        'customer'
    ).all()

    context = {
        'reminders': reminders,
        'overdue_reminders': overdue_reminders,
        'today_reminders': today_reminders,
        'upcoming_reminders': upcoming_reminders,

        'pending_count': pending.count(),
        'completed_count': Reminder.objects.filter(
            status='Completed'
        ).count(),

        'overdue_count': overdue_reminders.count(),
        'today_count': today_reminders.count(),
        'upcoming_count': upcoming_reminders.count(),

        'now': timezone.now(),
    }

    return render(request, 'reminders/reminder_list.html', context)


@login_required
def add_reminder(request):
    if request.method == 'POST':
        form = ReminderForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('reminders:list')
    else:
        form = ReminderForm()

    return render(request, 'reminders/reminder_form.html', {
        'form': form,
        'edit_mode': False,
    })


@login_required
def edit_reminder(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk)

    if request.method == 'POST':
        form = ReminderForm(request.POST, instance=reminder)

        if form.is_valid():
            form.save()
            return redirect('reminders:list')
    else:
        form = ReminderForm(instance=reminder)

    return render(request, 'reminders/reminder_form.html', {
        'form': form,
        'edit_mode': True,
    })


@login_required
def delete_reminder(request, pk):
    if request.method == 'POST':
        reminder = get_object_or_404(Reminder, pk=pk)
        reminder.delete()

    return redirect('reminders:list')


@login_required
def complete_reminder(request, pk):
    if request.method == 'POST':
        reminder = get_object_or_404(Reminder, pk=pk)
        reminder.status = 'Completed'
        reminder.save(update_fields=['status'])

    return redirect('reminders:list')

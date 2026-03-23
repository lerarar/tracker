from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from .models import MedicationLog
from datetime import datetime, timedelta
import calendar
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json


@login_required
def index(request):
    today = timezone.now().date()
    user = request.user

    # Получаем или создаем записи на сегодня
    morning_log, _ = MedicationLog.objects.get_or_create(
        user=user, date=today, med_type=MedicationLog.MORNING,
        defaults={'taken': False}
    )
    evening_log, _ = MedicationLog.objects.get_or_create(
        user=user, date=today, med_type=MedicationLog.EVENING,
        defaults={'taken': False}
    )

    # Календарь с марта 2026
    start_date = datetime(2026, 3, 1).date()
    end_date = datetime(2028, 12, 31).date()

    logs = MedicationLog.objects.filter(user=user, date__gte=start_date, date__lte=end_date)

    status_dict = {}
    for log in logs:
        status_dict[(log.date, log.med_type)] = log.taken

    calendar_data = []
    current_date = start_date

    while current_date <= end_date:
        year = current_date.year
        month = current_date.month
        _, num_days = calendar.monthrange(year, month)

        first_weekday = calendar.monthrange(year, month)[0]
        first_weekday = (first_weekday - 1) % 7

        days = []

        for _ in range(first_weekday):
            days.append({'day': '', 'empty': True})

        for day in range(1, num_days + 1):
            date_obj = datetime(year, month, day).date()
            morning_taken = status_dict.get((date_obj, MedicationLog.MORNING), False)
            evening_taken = status_dict.get((date_obj, MedicationLog.EVENING), False)
            days.append({
                'day': day,
                'date': date_obj.isoformat(),
                'morning_taken': morning_taken,
                'evening_taken': evening_taken,
                'both_taken': morning_taken and evening_taken,
                'empty': False
            })

        calendar_data.append({
            'year': year,
            'month': month,
            'month_name': calendar.month_name[month],
            'days': days
        })

        if month == 12:
            current_date = datetime(year + 1, 1, 1).date()
        else:
            current_date = datetime(year, month + 1, 1).date()

    context = {
        'morning_log': morning_log,
        'evening_log': evening_log,
        'calendar_data': calendar_data,
        'today': today.isoformat(),
    }
    return render(request, 'med_tracker/index.html', context)


@login_required
def take_medication(request, med_type):
    if request.method == 'POST':
        today = timezone.now().date()
        user = request.user

        if med_type == 'morning':
            log = MedicationLog.objects.get(user=user, date=today, med_type=MedicationLog.MORNING)
            if not log.taken:
                log.taken = True
                log.taken_at = timezone.now()
                log.save()
                messages.success(request, 'Ламотриджин отмечен')
        elif med_type == 'evening':
            log = MedicationLog.objects.get(user=user, date=today, med_type=MedicationLog.EVENING)
            if not log.taken:
                log.taken = True
                log.taken_at = timezone.now()
                log.save()
                messages.success(request, 'Феварин отмечен')

    return redirect('index')


@login_required
@csrf_exempt
def toggle_medication(request):
    """API для отметки/снятия отметки за любой день"""
    if request.method == 'POST':
        data = json.loads(request.body)
        date_str = data.get('date')
        med_type = data.get('med_type')
        taken = data.get('taken')

        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
            user = request.user

            log, created = MedicationLog.objects.get_or_create(
                user=user,
                date=date_obj,
                med_type=med_type,
                defaults={'taken': taken}
            )

            if not created:
                log.taken = taken
                if taken:
                    log.taken_at = timezone.now()
                else:
                    log.taken_at = None
                log.save()

            return JsonResponse({'success': True, 'taken': taken})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid method'})
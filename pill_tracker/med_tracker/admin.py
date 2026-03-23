from django.contrib import admin
from .models import MedicationLog

@admin.register(MedicationLog)
class MedicationLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'med_type', 'taken', 'taken_at']
    list_filter = ['user', 'date', 'med_type', 'taken']
    search_fields = ['user__username', 'date']
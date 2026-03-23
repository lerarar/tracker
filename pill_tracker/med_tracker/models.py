from django.db import models
from django.contrib.auth.models import User


class MedicationLog(models.Model):
    MORNING = 'morning'
    EVENING = 'evening'
    MED_TYPE_CHOICES = [
        (MORNING, 'Ламотриджин (утро)'),
        (EVENING, 'Феварин (вечер)'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    date = models.DateField(verbose_name="Дата приема")
    med_type = models.CharField(max_length=10, choices=MED_TYPE_CHOICES, verbose_name="Тип таблетки")
    taken = models.BooleanField(default=False, verbose_name="Принято")
    taken_at = models.DateTimeField(null=True, blank=True, verbose_name="Время отметки")

    class Meta:
        unique_together = ['user', 'date', 'med_type']
        verbose_name = "Запись о приеме"
        verbose_name_plural = "Записи о приеме"

    def __str__(self):
        return f"{self.user} - {self.date} - {self.get_med_type_display()}"
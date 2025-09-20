from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError


class Employee(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=100)
    joining_date = models.DateField(default=timezone.localdate)

    def __str__(self):
        return self.name


class Task(models.Model):
    STATUS_PENDING = 'PENDING'
    STATUS_IN_PROGRESS = 'IN_PROGRESS'
    STATUS_COMPLETED = 'COMPLETED'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_COMPLETED, 'Completed'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    due_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING
    )
    assigned_to = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='tasks'
    )

    def clean(self):
        # Prevent assigning > 5 pending tasks to the same employee
        if self.assigned_to and self.status == self.STATUS_PENDING:
            qs = Task.objects.filter(
                assigned_to=self.assigned_to,
                status=self.STATUS_PENDING
            )
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.count() >= 5:
                raise ValidationError('Employee cannot have more than 5 pending tasks.')

    def days_left(self):
        # Returns integer days left (negative if overdue)
        return (self.due_date - timezone.localdate()).days

    def __str__(self):
        return self.title

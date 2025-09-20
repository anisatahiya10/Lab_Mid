from django.contrib import admin
from django import forms
from django.db.models import Count
from .models import Employee, Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = '__all__'

    def clean(self):
        cleaned = super().clean()
        assigned = cleaned.get('assigned_to')
        status = cleaned.get('status')

        # Validation: no more than 5 pending tasks
        if assigned and status == Task.STATUS_PENDING:
            qs = Task.objects.filter(assigned_to=assigned, status=Task.STATUS_PENDING)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.count() >= 5:
                raise forms.ValidationError(
                    'This employee already has 5 pending tasks.'
                )
        return cleaned


class TaskAdmin(admin.ModelAdmin):
    form = TaskForm
    search_fields = ('title', 'description')
    list_filter = ('status',)
    list_display = ('title', 'assigned_employee', 'days_left_display', 'status')

    def assigned_employee(self, obj):
        return obj.assigned_to.name if obj.assigned_to else '-'
    assigned_employee.admin_order_field = 'assigned_to__name'
    assigned_employee.short_description = 'Assigned To'

    def days_left_display(self, obj):
        days = obj.days_left()
        if days < 0:
            return f"Overdue by {abs(days)} day(s)"
        return f"{days} day(s)"
    days_left_display.short_description = 'Days Left'


class TaskInline(admin.TabularInline):
    model = Task
    extra = 1
    fields = ('title', 'due_date', 'status')


class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'joining_date', 'tasks_count')
    search_fields = ('name', 'email')
    inlines = (TaskInline,)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_tasks_count=Count('tasks'))

    def tasks_count(self, obj):
        return getattr(obj, '_tasks_count', obj.tasks.count())
    tasks_count.short_description = 'Tasks Assigned'
    tasks_count.admin_order_field = '_tasks_count'


admin.site.register(Employee, EmployeeAdmin)
admin.site.register(Task, TaskAdmin)

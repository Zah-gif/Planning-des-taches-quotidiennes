from django.contrib import admin
from .models import Category, Task, Habit, HabitLog

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'user']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'priority', 'status', 'due_date', 'user']
    list_filter = ['status', 'priority']

@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'user']

@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ['habit', 'date']

from django.contrib import admin
from .models import Project, Task, TimeLog, Notification

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name','owner','created_at')
    search_fields = ('name',)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title','project','assignee','priority','due_date','status','percent_complete')
    list_filter = ('priority','status','due_date')
    search_fields = ('title','description')

@admin.register(TimeLog)
class TimeLogAdmin(admin.ModelAdmin):
    list_display = ('task','user','started_at','ended_at','duration_seconds')
    list_filter = ('user',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user','task','message','created_at','read')
    list_filter = ('read',)

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
# Create your models here.

class Project(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Task(models.Model):
    PRIORITY_CHOICES = [(1,'Low'),(2,'Normal'),(3,'High'),(4,'Urgent'),(5,'Critical')]
    STATUS_CHOICES = [('todo','To Do'),('inprogress','In Progress'),('paused','Paused'),('done','Done')]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks', null=True, blank=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority = models.IntegerField(choices=PRIORITY_CHOICES, default=2)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.DecimalField(max_digits=6, decimal_places=2, default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo')
    assignee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    percent_complete = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
    @property
    def is_overdue(self):
        return self.due_date and self.due_date <timezone.localdate() and self.status!='done'
    
    @property
    def urgency(self):
        if not self.due_date:
            return 0
        days=(self.due_date-timezone.localdate()).days
        return max(0,1/(days+1) if days>=0 else 2)
    
    def score(self):
        priority_weight = 0.6
        deadline_weight = 0.8
        effort_weight = 0.3
        completion_weight = 0.4
        remaining = float(self.estimated_hours) * (1 - self.percent_complete/100)
        return (priority_weight * self.priority +
                deadline_weight * self.urgency +
                completion_weight * (1 - self.percent_complete/100) -
                effort_weight * remaining)
    
class TimeLog(models.Model):
    task=models.ForeignKey(Task,on_delete=models.CASCADE,related_name='timelogs')
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    started_at=models.DateTimeField()
    ended_at=models.DateTimeField(null=True,blank=True)

    @property
    def duration_seconds(self):
        end=self.ended_at or timezone.now()
        return int((end-self.started_at).total_seconds())
    
    def __str__(self):
        return f"Log({self.user.username} - {self.task.title})"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notif({self.user.username}: {self.message[:20]}...)"
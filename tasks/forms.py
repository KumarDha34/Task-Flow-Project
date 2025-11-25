from django import forms
from .models import Task,Project

class ProjectForm(forms.ModelForm):
    class Meta:
        model=Project
        fields=['name','description']

class TaskForm(forms.ModelForm):
    class Meta:
        model=Task
        fields = ['project','title','description','priority','due_date','estimated_hours','status','assignee','percent_complete']
        widgets = {'due_date': forms.DateInput(attrs={'type':'date'})}
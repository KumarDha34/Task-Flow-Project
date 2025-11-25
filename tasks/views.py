from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone
from django.views.decorators.http import require_POST,require_GET
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt

from .models import Task, Project, TimeLog, Notification
from .forms import TaskForm, ProjectForm
from .utils import next_best_tasks_for

@login_required
def task_list(request):
    tasks = Task.objects.filter(assignee=request.user).select_related('project').order_by('-priority','due_date')
    suggested = next_best_tasks_for(request.user, limit=5)
    return render(request, 'tasks/task_list.html', {'tasks': tasks, 'suggested': suggested})

@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.assignee != request.user:
        return HttpResponseForbidden()
    running_log = task.timelogs.filter(user=request.user, ended_at__isnull=True).first()
    return render(request, 'tasks/task_detail.html', {'task': task, 'running_log': running_log})

@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save()
            messages.success(request, 'Task created')
            return redirect('tasks:task_detail', pk=task.pk)
    else:
        form = TaskForm(initial={'assignee': request.user.id})
    return render(request, 'tasks/task_form.html', {'form': form, 'title':'Create Task'})

@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.assignee != request.user and request.user != task.project.owner:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated')
            return redirect('tasks:task_detail', pk=task.pk)
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'title':'Edit Task'})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.assignee != request.user and request.user != task.project.owner:
        return HttpResponseForbidden()
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted')
        return redirect('tasks:task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})

@login_required
def project_update(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated')
            return redirect('tasks:project_list')
    else:
        form = ProjectForm(instance=project)
    return render(request, 'tasks/project_form.html', {'form': form, 'title':'Edit Project'})

@login_required
def project_list(request):
    projects = Project.objects.filter(owner=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            proj = form.save(commit=False)
            proj.owner = request.user
            proj.save()
            messages.success(request, 'Project created')
            return redirect('tasks:project_list')
    else:
        form = ProjectForm()
    return render(request, 'tasks/project_list.html', {'projects': projects, 'form': form})

@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
        return HttpResponseForbidden()
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted')
        return redirect('tasks:project_list')
    return render(request, 'tasks/project_confirm_delete.html', {'project': project})


@login_required
@require_POST
def start_timer(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.assignee != request.user:
        return HttpResponseForbidden()
    TimeLog.objects.filter(user=request.user, ended_at__isnull=True).update(ended_at=timezone.now())
    log = TimeLog.objects.create(task=task, user=request.user, started_at=timezone.now())
    return JsonResponse({'status':'started', 'log_id': log.id})

@login_required
@require_POST
def stop_timer(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.assignee != request.user:
        return HttpResponseForbidden()
    log = TimeLog.objects.filter(task=task, user=request.user, ended_at__isnull=True).first()
    if not log:
        return JsonResponse({'status':'noop'})
    log.ended_at = timezone.now()
    log.save()
    return JsonResponse({'status':'stopped', 'seconds': log.duration_seconds})


@login_required
@require_GET
def unread_notifications_count(request):
    count = request.user.notifications.filter(read=False).count()
    return JsonResponse({'unread': count})

@login_required
@require_GET
def recent_notifications(request):
    # return last 8 notifications
    notifs = request.user.notifications.order_by('-created_at')[:8]
    data = []
    for n in notifs:
        data.append({
            'id': n.id,
            'message': n.message,
            'task_id': n.task.id if n.task else None,
            'task_title': n.task.title if n.task else '',
            'created_at': n.created_at.isoformat(),
            'read': n.read,
        })
    return JsonResponse({'notifications': data})

@login_required
@require_POST
def mark_notification_read(request, pk):
    n = get_object_or_404(request.user.notifications, pk=pk)
    n.read = True
    n.save()
    return JsonResponse({'ok': True, 'id': n.id})
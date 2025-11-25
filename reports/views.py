from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import JsonResponse
from tasks.models import Task, TimeLog
from django.db.models import Count, Sum
from django.utils import timezone
import datetime

@login_required
def dashboard(request):
    user = request.user
    tasks = Task.objects.filter(assignee=user)
    stats = {
        'total': tasks.count(),
        'done': tasks.filter(status='done').count(),
        'inprogress': tasks.filter(status='inprogress').count(),
        'paused': tasks.filter(status='paused').count(),
        'overdue': tasks.filter(due_date__lt=timezone.localdate(), status__in=['todo','inprogress','paused']).count(),
    }

    total_seconds = 0
    for t in tasks:
        # only consider ended time logs; for running logs, include up to now
        for log in t.timelogs.filter(user=user):
            total_seconds += log.duration_seconds
    stats['time_spent_hours'] = round(total_seconds / 3600, 2)

    return render(request, 'reports/dashboard.html', {'stats': stats})


@login_required
def chart_data(request):
    """Return JSON used by Chart.js to build charts on frontend."""
    user = request.user
    tasks = Task.objects.filter(assignee=user)

    # Status breakdown
    status_counts = tasks.values('status').annotate(count=Count('id'))
    status_map = {'todo': 0, 'inprogress': 0, 'paused': 0, 'done': 0}
    for s in status_counts:
        status_map[s['status']] = s['count']

    # Tasks by priority
    priority_counts = tasks.values('priority').annotate(count=Count('id')).order_by('priority')
    pr_labels = []
    pr_data = []
    for p in priority_counts:
        pr_labels.append(f"P{p['priority']}")
        pr_data.append(p['count'])

    # Time spent over last 14 days (per day)
    today = timezone.localdate()
    days = [today - datetime.timedelta(days=i) for i in range(13, -1, -1)]
    day_labels = [d.strftime('%Y-%m-%d') for d in days]
    day_seconds = []
    for d in days:
        day_start = datetime.datetime.combine(d, datetime.time.min, tzinfo=timezone.get_current_timezone())
        day_end = datetime.datetime.combine(d, datetime.time.max, tzinfo=timezone.get_current_timezone())
        # sum durations of logs that intersect this day
        total = 0
        logs = TimeLog.objects.filter(user=user, started_at__lte=day_end, started_at__gte=day_start) \
                              | TimeLog.objects.filter(user=user, ended_at__lte=day_end, ended_at__gte=day_start)
        # Using a simple approach: sum duration_seconds for logs that started/ended in the day.
        for log in logs.distinct():
            # approximate: if log spans days it's counted fully on its present day(s)
            total += log.duration_seconds
        day_seconds.append(round(total / 3600, 2))  # hours

    payload = {
        'status': status_map,
        'priority_labels': pr_labels,
        'priority_data': pr_data,
        'day_labels': day_labels,
        'day_hours': day_seconds,
    }
    return JsonResponse(payload)

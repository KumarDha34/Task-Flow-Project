from .models import Task

def next_best_tasks_for(user, limit=5):
    qs = Task.objects.filter(assignee=user, status__in=['todo','inprogress','paused']).select_related('project')
    scored = sorted(qs, key=lambda t: t.score(), reverse=True)
    return scored[:limit]
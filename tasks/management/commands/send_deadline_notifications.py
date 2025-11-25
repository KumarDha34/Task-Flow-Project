from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from tasks.models import Task, Notification
import datetime

class Command(BaseCommand):
    help = 'Send notifications for tasks with due date approaching or overdue'

    def handle(self, *args, **options):
        now = timezone.now().date()
        upcoming = now + datetime.timedelta(days=1)  # next 24h (approx)
        tasks = Task.objects.filter(due_date__lte=upcoming, status__in=['todo','inprogress'])
        for t in tasks:
            msg = f"Task '{t.title}' is due on {t.due_date}."
            try:
                Notification.objects.create(user=t.assignee, task=t, message=msg)
            except Exception as e:
                self.stdout.write(self.style.WARNING(f"Notif create failed for task {t.pk}: {e}"))
            # send email (console backend during dev)
            if t.assignee.email:
                try:
                    send_mail(subject=f"Task due: {t.title}", message=msg,
                              from_email=settings.DEFAULT_FROM_EMAIL, recipient_list=[t.assignee.email], fail_silently=True)
                except Exception:
                    pass
            self.stdout.write(self.style.SUCCESS(f"Notified user {t.assignee} for task {t.pk}"))

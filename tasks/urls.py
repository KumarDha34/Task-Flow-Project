from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('projects/', views.project_list, name='project_list'),
    path('projects/<int:pk>/edit/', views.project_update, name='project_update'),
    path('projects/<int:pk>/delete/', views.project_delete, name='project_delete'),

    path('create/', views.task_create, name='task_create'),
    path('<int:pk>/', views.task_detail, name='task_detail'),
    path('<int:pk>/edit/', views.task_update, name='task_update'),
    path('<int:pk>/delete/', views.task_delete, name='task_delete'),

    path('<int:pk>/start/', views.start_timer, name='start_timer'),
    path('<int:pk>/stop/', views.stop_timer, name='stop_timer'),

    path('notifications/unread-count/', views.unread_notifications_count, name='notifications_unread_count'),
    path('notifications/recent/', views.recent_notifications, name='notifications_recent'),
    path('notifications/<int:pk>/read/', views.mark_notification_read, name='notification_mark_read'),
]

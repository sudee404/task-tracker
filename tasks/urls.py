from django.urls import path
from .views import TaskListView, TaskCreateView, TaskUpdateView, mark_complete, TaskDetailView

urlpatterns = [
    path('', TaskListView.as_view(), name='task_list'),
    path('add/', TaskCreateView.as_view(), name='task_add'),
    path('<uuid:pk>/', TaskDetailView.as_view(), name='task_detail'),
    path('<uuid:pk>/edit/', TaskUpdateView.as_view(), name='task_edit'),
    path('<uuid:pk>/complete/', mark_complete, name='task_complete'),
]
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from .models import Task
from .forms import TaskForm
from django.contrib import messages

class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        queryset = Task.objects.all()
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset

class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = '/tasks/'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Task created successfully!')
        return super().form_valid(form)

class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = '/tasks/'

    def form_valid(self, form):
        messages.success(self.request, 'Task updated successfully!')
        return super().form_valid(form)

    def get_queryset(self):

        return Task.objects.filter(
            Q(created_by=self.request.user) | Q(assigned_to=self.request.user)
        )


@login_required
def mark_complete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    
    if task.created_by != request.user and task.assigned_to != request.user:
        messages.error(request, 'You do not have permission to mark this task complete.')
        return redirect('task_list')
    
    if request.method == 'POST':
        task.status = 'complete'
        task.save()
        messages.success(request, 'Task marked as complete!')
        return redirect('task_list')
    
    return render(request, 'tasks/confirm_complete.html', {'task': task})
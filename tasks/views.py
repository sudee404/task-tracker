from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from .models import Task
from .forms import TaskForm
from django.contrib import messages
from django.utils import timezone


class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = "tasks/task_list.html"
    context_object_name = "tasks"

    def get_queryset(self):
        queryset = Task.objects.all()

        # Search filter
        query = self.request.GET.get("q")
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )

        # Status filter
        status = self.request.GET.get("status")
        if status:
            queryset = queryset.filter(status=status)

        # Priority filter
        priority = self.request.GET.get("priority")
        if priority:
            queryset = queryset.filter(priority=priority)

        # Ordering
        queryset = queryset.order_by("-created_at")

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        full_queryset = self.get_queryset()

        context["today"] = timezone.now()
        context["pending_count"] = full_queryset.filter(status="pending").count()
        context["in_progress_count"] = full_queryset.filter(
            status="in_progress"
        ).count()
        context["complete_count"] = full_queryset.filter(status="complete").count()

        context["total_count"] = Task.objects.count()
        context["request"] = self.request

        context["high_priority_count"] = full_queryset.filter(priority="high").count()
        context["medium_priority_count"] = full_queryset.filter(
            priority="medium"
        ).count()
        context["low_priority_count"] = full_queryset.filter(priority="low").count()

        return context


class TaskDetailView(LoginRequiredMixin, DetailView):
    model = Task
    template_name = "tasks/task_detail.html"
    context_object_name = "task"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["today"] = timezone.now().date()
        context["can_edit"] = self.can_edit_task()
        return context

    def can_edit_task(self):
        task = self.get_object()
        return (
            task.created_by == self.request.user
            or task.assigned_to == self.request.user
        )

    def get_queryset(self):
        return Task.objects.filter()


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = "tasks/task_form.html"
    success_url = "/tasks/"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Task created successfully!")
        return super().form_valid(form)


class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = "tasks/task_form.html"
    success_url = "/tasks/"

    def form_valid(self, form):
        messages.success(self.request, "Task updated successfully!")
        return super().form_valid(form)

    def get_queryset(self):
        return Task.objects.filter()


@login_required
def mark_complete(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if task.created_by != request.user and task.assigned_to != request.user:
        messages.error(
            request, "You do not have permission to mark this task complete."
        )
        return redirect("task_list")

    if request.method == "POST":
        task.status = "complete"
        task.save()
        messages.success(request, "Task marked as complete!")
        return redirect("task_list")

    return render(request, "tasks/confirm_complete.html", {"task": task})

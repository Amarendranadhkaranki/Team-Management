from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import AddMemberForm, ProjectForm, SignUpForm, TaskForm, TaskStatusForm
from .models import Project, ProjectMembership, Task


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Account created successfully.")
        return redirect("dashboard")
    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard_view(request):
    memberships = ProjectMembership.objects.filter(user=request.user).values_list("project_id", flat=True)
    tasks = Task.objects.filter(project_id__in=memberships)
    context = {
        "total_tasks": tasks.count(),
        "todo_count": tasks.filter(status=Task.Status.TODO).count(),
        "in_progress_count": tasks.filter(status=Task.Status.IN_PROGRESS).count(),
        "done_count": tasks.filter(status=Task.Status.DONE).count(),
        "overdue_count": tasks.filter(due_date__lt=timezone.now().date()).exclude(status=Task.Status.DONE).count(),
        "tasks_per_user": tasks.values("assigned_to__first_name", "assigned_to__email").annotate(total=Count("id")),
        "my_tasks": tasks.filter(assigned_to=request.user)[:8],
    }
    return render(request, "core/dashboard.html", context)


@login_required
def project_list(request):
    projects = Project.objects.filter(memberships__user=request.user).distinct()
    return render(request, "core/project_list.html", {"projects": projects})


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.created_by = request.user
        project.save()
        ProjectMembership.objects.create(project=project, user=request.user, role=ProjectMembership.Role.ADMIN)
        messages.success(request, "Project created.")
        return redirect("project_detail", project_id=project.id)
    return render(request, "core/project_form.html", {"form": form})


@login_required
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    membership = ProjectMembership.objects.filter(project=project, user=request.user).first()
    if not membership:
        return HttpResponseForbidden("You do not have access to this project.")
    tasks = project.tasks.select_related("assigned_to")
    members = project.memberships.select_related("user")
    return render(
        request,
        "core/project_detail.html",
        {
            "project": project,
            "membership": membership,
            "tasks": tasks,
            "members": members,
            "add_member_form": AddMemberForm(),
        },
    )


@login_required
def manage_members(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    admin_membership = ProjectMembership.objects.filter(
        project=project, user=request.user, role=ProjectMembership.Role.ADMIN
    ).exists()
    if not admin_membership:
        return HttpResponseForbidden("Admin access required.")
    if request.method == "POST":
        form = AddMemberForm(request.POST)
        if form.is_valid():
            user = User.objects.filter(email=form.cleaned_data["email"]).first()
            if not user:
                messages.error(request, "User with this email does not exist.")
            else:
                membership, created = ProjectMembership.objects.get_or_create(project=project, user=user)
                membership.role = form.cleaned_data["role"]
                membership.save()
                messages.success(request, "Member updated." if not created else "Member added.")
    return redirect("project_detail", project_id=project.id)


@login_required
def remove_member(request, project_id, user_id):
    project = get_object_or_404(Project, id=project_id)
    if not ProjectMembership.objects.filter(
        project=project, user=request.user, role=ProjectMembership.Role.ADMIN
    ).exists():
        return HttpResponseForbidden("Admin access required.")
    if project.created_by_id == user_id:
        messages.error(request, "Project creator cannot be removed.")
    else:
        ProjectMembership.objects.filter(project=project, user_id=user_id).delete()
        messages.success(request, "Member removed.")
    return redirect("project_detail", project_id=project.id)


@login_required
def task_create(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if not ProjectMembership.objects.filter(
        project=project, user=request.user, role=ProjectMembership.Role.ADMIN
    ).exists():
        return HttpResponseForbidden("Admin access required.")
    form = TaskForm(request.POST or None, project=project)
    if request.method == "POST" and form.is_valid():
        task = form.save(commit=False)
        task.project = project
        task.created_by = request.user
        task.save()
        messages.success(request, "Task created.")
        return redirect("project_detail", project_id=project.id)
    return render(request, "core/task_form.html", {"form": form, "project": project})


@login_required
def task_update_status(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    membership = ProjectMembership.objects.filter(project=task.project, user=request.user).first()
    if not membership:
        return HttpResponseForbidden("Access denied.")
    can_update = membership.role == ProjectMembership.Role.ADMIN or task.assigned_to_id == request.user.id
    if not can_update:
        return HttpResponseForbidden("You can only update your assigned tasks.")
    form = TaskStatusForm(request.POST or None, instance=task)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Task status updated.")
        return redirect("project_detail", project_id=task.project.id)
    return render(request, "core/task_status_form.html", {"form": form, "task": task})

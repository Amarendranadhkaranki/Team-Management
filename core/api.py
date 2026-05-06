import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from .models import Project, ProjectMembership, Task


def _project_access(user, project_id, admin_required=False):
    filters = {"project_id": project_id, "user": user}
    if admin_required:
        filters["role"] = ProjectMembership.Role.ADMIN
    return ProjectMembership.objects.filter(**filters).exists()


@login_required
@require_GET
def projects_api(request):
    projects = (
        Project.objects.filter(memberships__user=request.user)
        .distinct()
        .values("id", "name", "description", "created_at")
    )
    return JsonResponse({"results": list(projects)})


@csrf_exempt
@login_required
@require_http_methods(["GET", "POST"])
def tasks_api(request, project_id):
    if not _project_access(request.user, project_id):
        return JsonResponse({"error": "Forbidden"}, status=403)

    if request.method == "GET":
        tasks = Task.objects.filter(project_id=project_id).values(
            "id", "title", "description", "due_date", "priority", "status", "assigned_to_id"
        )
        return JsonResponse({"results": list(tasks)})

    if not _project_access(request.user, project_id, admin_required=True):
        return JsonResponse({"error": "Only admins can create tasks."}, status=403)

    payload = json.loads(request.body.decode("utf-8"))
    required = {"title", "due_date", "assigned_to_id"}
    if not required.issubset(payload):
        return JsonResponse({"error": "Missing required fields."}, status=400)

    task = Task.objects.create(
        project_id=project_id,
        title=payload["title"],
        description=payload.get("description", ""),
        due_date=payload["due_date"],
        priority=payload.get("priority", Task.Priority.MEDIUM),
        status=payload.get("status", Task.Status.TODO),
        assigned_to_id=payload["assigned_to_id"],
        created_by=request.user,
    )
    return JsonResponse({"id": task.id, "message": "Task created."}, status=201)

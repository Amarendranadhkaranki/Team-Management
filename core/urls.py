from django.contrib.auth import views as auth_views
from django.urls import path

from . import api, views

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("projects/", views.project_list, name="project_list"),
    path("projects/new/", views.project_create, name="project_create"),
    path("projects/<int:project_id>/", views.project_detail, name="project_detail"),
    path("projects/<int:project_id>/members/add/", views.manage_members, name="manage_members"),
    path("projects/<int:project_id>/members/<int:user_id>/remove/", views.remove_member, name="remove_member"),
    path("projects/<int:project_id>/tasks/new/", views.task_create, name="task_create"),
    path("tasks/<int:task_id>/status/", views.task_update_status, name="task_update_status"),
    path("api/projects/", api.projects_api, name="api_projects"),
    path("api/projects/<int:project_id>/tasks/", api.tasks_api, name="api_tasks"),
]

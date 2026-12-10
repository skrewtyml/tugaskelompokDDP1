from django.urls import path
from . import views


app_name = "programs"


urlpatterns = [
    # Work Program
    path("", views.program_list, name="program_list"),
    path("create/", views.program_create, name="program_create"),
    path(
        "<int:program_id>/edit/",
        views.program_edit,
        name="program_edit",
    ),
    path(
        "<int:program_id>/delete/",
        views.program_delete,
        name="program_delete",
    ),

    # Task Management
    path(
        "<int:program_id>/tasks/",
        views.task_list,
        name="task_list",
    ),
    path(
        "<int:program_id>/tasks/create/",
        views.task_create,
        name="task_create",
    ),
    path(
        "<int:program_id>/tasks/<int:task_id>/edit/",
        views.task_edit,
        name="task_edit",
    ),
    path(
        "<int:program_id>/tasks/<int:task_id>/update-status/",
        views.task_update_status,
        name="task_update_status",
    ),
    path(
        "<int:program_id>/tasks/<int:task_id>/delete/",
        views.task_delete,
        name="task_delete",
    ),
]
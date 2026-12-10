from django.urls import path
from . import views


urlpatterns = [
    path(
        "",
        views.workspace_home,
        name="workspace_home",
    ),
    path(
        "structure/",
        views.organization_structure,
        name="organization_structure",
    ),
    path(
        "structure/create/",
        views.division_create,
        name="division_create",
    ),
    path(
        "members/",
        views.member_management,
        name="member_management",
    ),
    path(
        "members/<int:member_id>/edit/",
        views.member_edit,
        name="member_edit",
    ),
    path(
        "edit/",
        views.workspace_edit,
        name="workspace_edit",
    ),
    path(
        "delete/",
        views.workspace_delete,
        name="workspace_delete",
    ),
]
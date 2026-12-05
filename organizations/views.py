
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from organizations.access import get_workspace_and_membership


@login_required
def home(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    context = {
        "workspace": workspace,
        "membership": membership,
    }

    return render(request, "home.html", context)


@login_required
def organization_structure(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    context = {
        "workspace": workspace,
        "membership": membership,
    }

    return render(
        request,
        "organizations/structure.html",
        context
    )


@login_required
def member_management(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    context = {
        "workspace": workspace,
        "membership": membership,
    }

    return render(
        request,
        "organizations/members.html",
        context
    )

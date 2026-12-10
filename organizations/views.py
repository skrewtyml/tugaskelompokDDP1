from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q, Count
from django.views.decorators.http import require_POST

from .models import Workspace, Membership, Division, Period
from .forms import (
    WorkspaceForm,
    JoinWorkspaceForm,
    DivisionForm,
    MembershipForm,
    WorkspaceProfileForm,
)
from .access import (
    get_workspace_and_membership,
    is_inti,
    can_manage_members,
)


def home(request):
    if request.user.is_authenticated:
        memberships = Membership.objects.filter(
            user=request.user
        ).select_related("workspace")
    else:
        memberships = Membership.objects.none()

    return render(request, "landing.html", {
        "memberships": memberships,
        "workspace_form": WorkspaceForm(),
        "join_form": JoinWorkspaceForm(),
    })


@login_required
@require_POST
def workspace_create(request):
    form = WorkspaceForm(request.POST)

    if form.is_valid():
        with transaction.atomic():
            workspace = form.save(commit=False)
            workspace.created_by = request.user
            workspace.save()

            Membership.objects.create(
                user=request.user,
                workspace=workspace,
                role=Membership.Role.SUPER_ADMIN,
            )

            Period.objects.create(
                workspace=workspace,
                name="Periode Pertama",
                is_active=True,
            )

        messages.success(request, "Workspace berhasil dibuat.")

        return redirect(
            "workspace_home",
            workspace_id=workspace.id,
        )

    messages.error(request, form.errors.as_text())
    return redirect("home")


@login_required
@require_POST
def workspace_join(request):
    form = JoinWorkspaceForm(request.POST)

    if form.is_valid():
        workspace = Workspace.objects.filter(
            invite_code=form.cleaned_data["invite_code"]
        ).first()

        if workspace is None:
            messages.error(request, "Invite code tidak valid.")
            return redirect("home")

        Membership.objects.get_or_create(
            user=request.user,
            workspace=workspace,
            defaults={"role": Membership.Role.MEMBER},
        )

        return redirect(
            "workspace_home",
            workspace_id=workspace.id,
        )

    messages.error(request, form.errors.as_text())
    return redirect("home")


@login_required
def workspace_home(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    period = workspace.periods.filter(
        is_active=True
    ).order_by("-id").first()

    return render(request, "home.html", {
        "workspace": workspace,
        "membership": membership,
        "period": period,
        "member_count": workspace.memberships.count(),
        "division_count": workspace.divisions.count(),
        "can_invite": can_manage_members(membership),
        "can_edit_workspace": can_manage_members(membership),
    })

@login_required
def workspace_edit(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    if not can_manage_members(membership):
        raise PermissionDenied

    form = WorkspaceProfileForm(
        request.POST if request.method == "POST" else None,
        instance=workspace,
    )

    if request.method == "POST" and form.is_valid():
        form.save()

        messages.success(
            request,
            "Profil workspace berhasil diperbarui."
        )

        return redirect(
            "workspace_home",
            workspace_id=workspace.id,
        )

    return render(request, "organizations/workspace_edit.html", {
        "workspace": workspace,
        "membership": membership,
        "form": form,
    })


@login_required
@require_POST
def workspace_delete(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    if not can_manage_members(membership):
        raise PermissionDenied

    confirmation = request.POST.get("confirmation", "")

    if confirmation != workspace.name:
        messages.error(
            request,
            "Nama workspace tidak sesuai."
        )

        return redirect(
            "workspace_edit",
            workspace_id=workspace.id,
        )

    workspace_name = workspace.name
    workspace.delete()

    messages.success(
        request,
        f"Workspace '{workspace_name}' berhasil dihapus."
    )

    return redirect("home")

@login_required
def organization_structure(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    divisions = Division.objects.filter(
        workspace=workspace
    ).annotate(
        member_count=Count(
            "memberships",
            filter=Q(memberships__workspace=workspace),
        )
    ).order_by("name")

    executives = Membership.objects.filter(
        workspace=workspace,
        role__in=[
            Membership.Role.SUPER_ADMIN,
            Membership.Role.EXECUTIVE,
        ],
    ).select_related("user")

    division_heads = Membership.objects.filter(
        workspace=workspace,
        role=Membership.Role.DIVISION_HEAD,
    ).select_related("user")

    period = workspace.periods.filter(
        is_active=True
    ).order_by("-id").first()

    return render(request, "organizations/structure.html", {
        "workspace": workspace,
        "membership": membership,
        "divisions": divisions,
        "executives": executives,
        "division_heads": division_heads,
        "period": period,
        "can_add_division": is_inti(membership),
        "division_form": DivisionForm(),
    })


@login_required
@require_POST
def division_create(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    if not is_inti(membership):
        raise PermissionDenied

    form = DivisionForm(request.POST)

    if form.is_valid():
        _, created = Division.objects.get_or_create(
            workspace=workspace,
            name=form.cleaned_data["name"],
        )

        if created:
            messages.success(request, "Divisi berhasil dibuat.")
        else:
            messages.error(request, "Nama divisi sudah digunakan.")
    else:
        messages.error(request, form.errors.as_text())

    return redirect(
        "organization_structure",
        workspace_id=workspace.id,
    )


@login_required
def member_management(request, workspace_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    members = Membership.objects.filter(
        workspace=workspace
    ).select_related("user", "division").order_by(
        "user__username"
    )

    search = request.GET.get("q", "").strip()
    division = request.GET.get("division", "")
    role = request.GET.get("role", "")

    if search:
        members = members.filter(
            Q(user__username__icontains=search)
            | Q(user__first_name__icontains=search)
            | Q(user__last_name__icontains=search)
            | Q(user__email__icontains=search)
        )

    if division.isdecimal():
        members = members.filter(division_id=int(division))

    if role in Membership.Role.values:
        members = members.filter(role=role)

    return render(request, "organizations/members.html", {
        "workspace": workspace,
        "membership": membership,
        "members": members,
        "divisions": workspace.divisions.order_by("name"),
        "roles": Membership.Role.choices,
        "can_edit_members": can_manage_members(membership),
        "search": search,
        "selected_division": division,
        "selected_role": role,
    })


@login_required
def member_edit(request, workspace_id, member_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    if not can_manage_members(membership):
        raise PermissionDenied

    member = get_object_or_404(
        Membership,
        pk=member_id,
        workspace=workspace,
    )

    # Mencegah admin mengubah role dirinya sendiri.
    if member.pk == membership.pk:
        raise PermissionDenied

    form = MembershipForm(
        request.POST if request.method == "POST" else None,
        instance=member,
        workspace=workspace,
    )

    if request.method == "POST" and form.is_valid():
        form.save()

        messages.success(request, "Data anggota berhasil diubah.")

        return redirect(
            "member_management",
            workspace_id=workspace.id,
        )

    return render(request, "organizations/member_form.html", {
        "workspace": workspace,
        "membership": membership,
        "member": member,
        "form": form,
    })
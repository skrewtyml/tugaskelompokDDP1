from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404

from .models import Membership, Visibility, Workspace

# Pengurus inti = Super Admin dan Executive Board
INTI_ROLES = (Membership.Role.SUPER_ADMIN, Membership.Role.EXECUTIVE)


def get_membership(user, workspace):
    """Keanggotaan user di workspace itu, atau None kalau bukan anggota."""
    if not user.is_authenticated:
        return None
    return (
        Membership.objects.filter(user=user, workspace=workspace)
        .select_related("division")
        .first()
    )


def is_inti(membership):
    return membership is not None and membership.role in INTI_ROLES


def can_view(membership, visibility, division_id=None):
    """Boleh melihat item dengan visibilitas tertentu?"""
    if membership is None:
        return False
    if is_inti(membership):
        return True
    if visibility == Visibility.ORGANIZATION:
        return True
    if visibility == Visibility.DIVISION:
        return division_id is not None and membership.division_id == division_id
    return False  # executive-only


def can_manage(membership, division_id=None):
    """Boleh mengubah item di divisi itu?"""
    if membership is None:
        return False
    if is_inti(membership):
        return True
    return (
        membership.role == Membership.Role.DIVISION_HEAD
        and division_id is not None
        and membership.division_id == division_id
    )


def filter_visible(queryset, membership, division_field="division"):
    """Sisakan hanya item yang boleh dilihat membership ini.

    PENTING: queryset harus sudah difilter ke workspace yang sama
    dengan membership.
    """
    if membership is None:
        return queryset.none()
    if is_inti(membership):
        return queryset
    condition = Q(visibility=Visibility.ORGANIZATION)
    if membership.division_id is not None:
        condition |= Q(
            visibility=Visibility.DIVISION,
            **{division_field: membership.division_id},
        )
    return queryset.filter(condition)


def get_workspace_and_membership(request, workspace_id):
    """Pintu masuk semua view yang berurusan dengan workspace.

    404 kalau workspace tidak ada ATAU user bukan anggotanya
    (supaya keberadaan workspace tidak bocor).
    """
    workspace = get_object_or_404(Workspace, pk=workspace_id)
    membership = get_membership(request.user, workspace)
    if membership is None:
        raise Http404
    return workspace, membership

def is_task_participant(membership, task):
    """Membership ini salah satu assignee task?"""
    if membership is None:
        return False
    return task.assignees.filter(pk=membership.pk).exists()


def can_update_task(membership, task):
    """Boleh mengubah status task: pengurus yang berwenang, atau assignee-nya."""
    if membership is None:
        return False
    if membership.workspace_id != task.program.period.workspace_id:
        return False  # membership dari workspace lain
    return can_manage(membership, task.program.division_id) or is_task_participant(
        membership, task
    )

def can_manage_members(membership):
    return (
        membership is not None
        and membership.role == Membership.Role.SUPER_ADMIN
    )
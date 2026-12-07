from organizations.models import Task
from .forms import TaskForm

from django.shortcuts import get_object_or_404

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from organizations.access import can_manage

from .forms import WorkProgramForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from django.http import HttpResponse

from organizations.models import WorkProgram
from organizations.access import (
    get_workspace_and_membership,
    filter_visible,
    can_manage,
    is_task_participant,
    can_update_task,
)


@login_required
def program_list(request, workspace_id):
    # 1. Memeriksa workspace dan keanggotaan user
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    # 2. Mengambil program kerja dari workspace tersebut
    programs = WorkProgram.objects.filter(
        period__workspace=workspace
    ).select_related(
        "period",
        "division",
        "pic__user",
    )

    # 3. Memfilter program sesuai hak akses user
    programs = filter_visible(programs, membership)

    # 4. Menampilkan halaman Work Programs
    context = {
        "workspace": workspace,
        "programs": programs,
        "membership": membership,
        "can_create_program": can_manage(
            membership,
            division_id=membership.division_id,
        ),
    }

    return render(
        request,
        "programs/program_list.html",
        context,
    )
@login_required
def program_create(request, workspace_id):
    # 1. Memeriksa workspace dan membership
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    if not can_manage(membership, division_id=membership.division_id):
        raise PermissionDenied

    # 2. Membuat form berdasarkan workspace
    form = WorkProgramForm(
        request.POST or None,
        workspace=workspace,
    )

    # 3. Membatasi pilihan divisi sesuai hak akses
    if membership.role == "division_head":
        form.fields["division"].queryset = (
            form.fields["division"].queryset.filter(
                id=membership.division_id
            )
        )

    # 4. Jika form dikirim
    if request.method == "POST":
        if form.is_valid():

            division = form.cleaned_data["division"]

            # 5. Memeriksa izin membuat program
            if not can_manage(
                membership,
                division_id=division.id if division else None,
            ):
                raise PermissionDenied

            # 6. Menyimpan program kerja
            program = form.save()

            messages.success(
                request,
                f"Program kerja '{program.name}' berhasil dibuat!"
            )

            return redirect(
                "programs:program_list",
                workspace_id=workspace.id,
            )

    # 7. Menampilkan halaman form
    context = {
        "workspace": workspace,
        "form": form,
    }

    return render(
        request,
        "programs/program_form.html",
        context,
    )

@login_required
def program_edit(request, workspace_id, program_id):
    # 1. Memeriksa workspace dan membership
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    # 2. Mengambil program kerja yang boleh dilihat user
    programs = WorkProgram.objects.filter(
        period__workspace=workspace
    )
    programs = filter_visible(programs, membership)

    program = get_object_or_404(
        programs,
        id=program_id
    )

    # Memastikan user punya izin mengedit program
    if not can_manage(
        membership,
        division_id=program.division_id,
    ):
        raise PermissionDenied

    # 3. Membuat form dengan data program yang sudah ada
    form = WorkProgramForm(
        request.POST or None,
        instance=program,
        workspace=workspace,
    )

    # 4. Membatasi pilihan divisi untuk Division Head
    if membership.role == "division_head":
        form.fields["division"].queryset = (
            form.fields["division"].queryset.filter(
                id=membership.division_id
            )
        )

    # 5. Memproses form ketika disubmit
    if request.method == "POST":
        if form.is_valid():
            division = form.cleaned_data["division"]

            if not can_manage(
                membership,
                division_id=division.id if division else None,
            ):
                raise PermissionDenied

            updated_program = form.save()

            messages.success(
                request,
                f"Program kerja '{updated_program.name}' berhasil diperbarui!"
            )

            return redirect(
                "programs:program_list",
                workspace_id=workspace.id,
            )

    # 6. Menampilkan form edit
    context = {
        "workspace": workspace,
        "form": form,
        "program": program,
    }

    return render(
        request,
        "programs/program_form.html",
        context,
    )

@login_required
def program_delete(request, workspace_id, program_id):
    # 1. Memeriksa workspace dan membership
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    # 2. Mengambil program yang boleh dilihat user
    programs = WorkProgram.objects.filter(
        period__workspace=workspace
    )
    programs = filter_visible(programs, membership)

    program = get_object_or_404(
        programs,
        id=program_id
    )

    # 3. Memastikan user punya izin menghapus
    if not can_manage(
        membership,
        division_id=program.division_id,
    ):
        raise PermissionDenied

    if request.method == "POST":
        program_name = program.name
        program.delete()

        messages.success(
            request,
            f"Program kerja '{program_name}' berhasil dihapus!"
        )

        return redirect(
            "programs:program_list",
            workspace_id=workspace.id,
        )

    # 4. Menampilkan halaman konfirmasi
    return render(
        request,
        "programs/program_confirm_delete.html",
        {
            "workspace": workspace,
            "program": program,
        },
    )

@login_required
def task_list(request, workspace_id, program_id):
    # 1. Memeriksa workspace dan membership
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    # 2. Mengambil program kerja dari workspace
    programs = WorkProgram.objects.filter(
        period__workspace=workspace
    )
    programs = filter_visible(programs, membership)

    program = get_object_or_404(
        programs,
        id=program_id
    )

    # 3. Mengambil task dari program tersebut
    tasks = Task.objects.filter(
        program=program
    ).prefetch_related(
        "assignees__user"
    )   

    # 4. Memfilter task sesuai hak akses user
    tasks = filter_visible(
        tasks,
        membership,
        division_field="program__division",
    )
    # 5. Menghitung jumlah task berdasarkan status
    total_tasks = tasks.count()

    todo_tasks = tasks.filter(
        status="not_started"
    ).count()

    in_progress_tasks = tasks.filter(
        status="in_progress"
    ).count()

    completed_tasks = tasks.filter(
        status="completed"
    ).count()

    # 6. Menghitung persentase progress
    progress_percentage = (
        round((completed_tasks / total_tasks) * 100)
        if total_tasks > 0
        else 0
    )

    # 5. Menampilkan halaman Task Board
    for task in tasks:
        task.can_update_status = (
            can_manage(membership, division_id=program.division_id)
            or is_task_participant(membership, task)
    )
    context = {
        "workspace": workspace,
        "membership": membership,
        "program": program,
        "tasks": tasks,
        "total_tasks": total_tasks,
        "todo_tasks": todo_tasks,
        "in_progress_tasks": in_progress_tasks,
        "completed_tasks": completed_tasks,
        "progress_percentage": progress_percentage,
    }

    return render(
        request,
        "programs/task_list.html",
        context,
    )

@login_required
def task_create(request, workspace_id, program_id):
    # 1. Memeriksa workspace dan membership
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    # 2. Mengambil program kerja
    programs = WorkProgram.objects.filter(
        period__workspace=workspace
    )
    programs = filter_visible(programs, membership)

    program = get_object_or_404(programs, id=program_id)

    # 3. Memeriksa izin membuat task
    if not can_manage(membership, division_id=program.division_id):
        raise PermissionDenied

    # 4. Membuat form task
    form = TaskForm(
        request.POST or None,
        workspace=workspace,
    )

    # 5. Memproses form
    if request.method == "POST":
        if form.is_valid():
            task = form.save(commit=False)
            task.program = program
            task.save()
            form.save_m2m()

            messages.success(
                request,
                f"Task '{task.title}' berhasil dibuat!"
            )

            return redirect(
                "programs:task_list",
                workspace_id=workspace.id,
                program_id=program.id,
            )

    # 6. Menampilkan form
    return render(
        request,
        "programs/task_form.html",
        {
            "workspace": workspace,
            "program": program,
            "form": form,
        },
    )

@login_required
def task_edit(request, workspace_id, program_id, task_id):
    # 1. Memeriksa workspace dan membership
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    # 2. Mengambil program kerja
    programs = WorkProgram.objects.filter(
        period__workspace=workspace
    )
    programs = filter_visible(programs, membership)

    program = get_object_or_404(programs, id=program_id)

    # 3. Memeriksa izin mengedit
    if not can_manage(membership, division_id=program.division_id):
        raise PermissionDenied

    # 4. Mengambil task dari program tersebut
    task = get_object_or_404(
        Task.objects.filter(program=program),
        id=task_id,
    )

    # 5. Membuat form edit dengan data lama
    form = TaskForm(
        request.POST or None,
        instance=task,
        workspace=workspace,
    )

    # 6. Memproses perubahan
    if request.method == "POST":
        if form.is_valid():
            updated_task = form.save()

            messages.success(
                request,
                f"Task '{updated_task.title}' berhasil diperbarui!"
            )

            return redirect(
                "programs:task_list",
                workspace_id=workspace.id,
                program_id=program.id,
            )

    # 7. Menampilkan form edit
    return render(
        request,
        "programs/task_form.html",
        {
            "workspace": workspace,
            "program": program,
            "task": task,
            "form": form,
        },
    )

@login_required
def task_delete(request, workspace_id, program_id, task_id):
    # 1. Memeriksa workspace dan membership
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    # 2. Mengambil program kerja
    programs = WorkProgram.objects.filter(
        period__workspace=workspace
    )
    programs = filter_visible(programs, membership)

    program = get_object_or_404(programs, id=program_id)

    # 3. Memeriksa izin menghapus
    if not can_manage(membership, division_id=program.division_id):
        raise PermissionDenied

    # 4. Mengambil task
    task = get_object_or_404(
        Task.objects.filter(program=program),
        id=task_id,
    )

    # 5. Menghapus task jika dikonfirmasi
    if request.method == "POST":
        task_title = task.title
        task.delete()

        messages.success(
            request,
            f"Task '{task_title}' berhasil dihapus!"
        )

        return redirect(
            "programs:task_list",
            workspace_id=workspace.id,
            program_id=program.id,
        )

    # 6. Menampilkan halaman konfirmasi
    return render(
        request,
        "programs/task_confirm_delete.html",
        {
            "workspace": workspace,
            "program": program,
            "task": task,
        },
    )

@login_required
def task_update_status(request, workspace_id, program_id, task_id):
    workspace, membership = get_workspace_and_membership(
        request, workspace_id
    )

    program = get_object_or_404(
        WorkProgram.objects.filter(period__workspace=workspace),
        id=program_id,
    )

    task = get_object_or_404(
        Task.objects.filter(program=program),
        id=task_id,
    )

    # Memeriksa apakah user boleh mengubah status
    if not can_update_task(membership, task):
        raise PermissionDenied

    if request.method == "POST":
        new_status = request.POST.get("status")

        valid_statuses = [
            "not_started",
            "in_progress",
            "completed",
        ]

        if new_status in valid_statuses:
            task.status = new_status
            task.save(update_fields=["status"])

            messages.success(
                request,
                f"Status task '{task.title}' berhasil diperbarui!"
            )

    return redirect(
        "programs:task_list",
        workspace_id=workspace.id,
        program_id=program.id,
    )
# Create your views here.

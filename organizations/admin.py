from django.contrib import admin

from .models import Division, Membership, Period, Task, WorkProgram, Workspace

admin.site.register(Workspace)
admin.site.register(Division)
admin.site.register(Period)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "workspace", "division", "role")


@admin.register(WorkProgram)
class WorkProgramAdmin(admin.ModelAdmin):
    list_display = ("name", "period", "division", "pic", "status", "deadline")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "program", "status", "deadline")
    filter_horizontal = ("assignees",)
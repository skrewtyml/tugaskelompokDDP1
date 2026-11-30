from django.contrib import admin

from .models import Division, Membership, Workspace

admin.site.register(Workspace)
admin.site.register(Division)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "workspace", "division", "role")
import secrets

from django.conf import settings
from django.db import models


def generate_invite_code():
    return secrets.token_urlsafe(6)


class Workspace(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    invite_code = models.CharField(
        max_length=20, unique=True, default=generate_invite_code
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_workspaces",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class BannerTheme(models.TextChoices):
        OCEAN = "ocean", "Ocean"
        FOREST = "forest", "Forest"
        SUNSET = "sunset", "Sunset"
        VIOLET = "violet", "Violet"
        SLATE = "slate", "Slate"
        ROSE = "rose", "Rose"

    banner_theme = models.CharField(
        max_length=20,
        choices=BannerTheme.choices,
        default=BannerTheme.OCEAN,
    )

    def __str__(self):
        return self.name

    

class Division(models.Model):
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="divisions"
    )
    name = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "name"], name="unique_division_per_workspace"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.workspace.name})"


class Membership(models.Model):
    class Role(models.TextChoices):
        SUPER_ADMIN = "super_admin", "Super Admin"
        EXECUTIVE = "executive", "Executive Board"
        DIVISION_HEAD = "division_head", "Division Head"
        MEMBER = "member", "Member"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="memberships"
    )
    division = models.ForeignKey(
        Division,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="memberships",
    )
    position = models.CharField(max_length=100, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "workspace"], name="unique_membership"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.workspace.name} ({self.role})"

class Status(models.TextChoices):
    NOT_STARTED = "not_started", "Not Started"
    IN_PROGRESS = "in_progress", "In Progress"
    COMPLETED = "completed", "Completed"


class Visibility(models.TextChoices):
    ORGANIZATION = "organization", "Organization-wide"
    DIVISION = "division", "Division-only"
    EXECUTIVE = "executive", "Executive-only"


class Period(models.Model):
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="periods"
    )
    name = models.CharField(max_length=100)  # misalnya "Kepengurusan 2026"
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.workspace.name})"


class WorkProgram(models.Model):
    period = models.ForeignKey(
        Period, on_delete=models.CASCADE, related_name="programs"
    )
    division = models.ForeignKey(
        Division, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="programs",
    )
    pic = models.ForeignKey(
        Membership, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="led_programs",
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NOT_STARTED
    )
    visibility = models.CharField(
        max_length=20, choices=Visibility.choices, default=Visibility.ORGANIZATION
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Task(models.Model):
    program = models.ForeignKey(
        WorkProgram, on_delete=models.CASCADE, related_name="tasks"
    )
    assignees = models.ManyToManyField(
        Membership, blank=True, related_name="assigned_tasks"
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    deadline = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NOT_STARTED
    )
    visibility = models.CharField(
        max_length=20, choices=Visibility.choices, default=Visibility.ORGANIZATION
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
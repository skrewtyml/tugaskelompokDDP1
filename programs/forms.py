from django import forms

from organizations.models import (
    WorkProgram,
    Period,
    Division,
    Membership,
    Task,
)


class WorkProgramForm(forms.ModelForm):

    class Meta:
        model = WorkProgram

        fields = [
            "period",
            "division",
            "pic",
            "name",
            "description",
            "start_date",
            "deadline",
            "status",
            "visibility",
        ]

        widgets = {
            "start_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "deadline": forms.DateInput(
                attrs={"type": "date"}
            ),
            "description": forms.Textarea(
                attrs={"rows": 4}
            ),
        }

    def __init__(self, *args, workspace=None, **kwargs):
        super().__init__(*args, **kwargs)

        if workspace is not None:
            self.fields["period"].queryset = Period.objects.filter(
                workspace=workspace
            )

            self.fields["division"].queryset = Division.objects.filter(
                workspace=workspace
            )

            self.fields["pic"].queryset = Membership.objects.filter(
                workspace=workspace
            ).select_related("user")


class TaskForm(forms.ModelForm):

    class Meta:
        model = Task

        fields = [
            "assignees",
            "title",
            "description",
            "deadline",
            "status",
            "visibility",
        ]

        widgets = {
            "deadline": forms.DateInput(
                attrs={"type": "date"}
            ),
            "description": forms.Textarea(
                attrs={"rows": 4}
            ),
            "assignees": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, workspace=None, **kwargs):
        super().__init__(*args, **kwargs)

        if workspace is not None:
            self.fields["assignees"].queryset = (
                Membership.objects.filter(
                    workspace=workspace
                ).select_related("user")
            )

        self.fields["assignees"].label_from_instance = (
            lambda member:
            f"{member.user.get_full_name() or member.user.username}"
            f" — {member.get_role_display()}"
        )

from django import forms

from .models import Workspace, Division, Membership


class WorkspaceForm(forms.ModelForm):
    class Meta:
        model = Workspace
        fields = ["name", "description"]

class WorkspaceProfileForm(forms.ModelForm):

    class Meta:
        model = Workspace

        fields = [
            "name",
            "description",
            "banner_theme",
        ]

        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 4}
            ),
            "banner_theme": forms.RadioSelect(),
        }

        labels = {
            "name": "Organization Name",
            "description": "Description",
            "banner_theme": "Banner Appearance",
        }

class JoinWorkspaceForm(forms.Form):
    invite_code = forms.CharField(
        max_length=20,
        label="Invite Code",
    )


class DivisionForm(forms.ModelForm):
    class Meta:
        model = Division
        fields = ["name"]


class MembershipForm(forms.ModelForm):
    class Meta:
        model = Membership
        fields = ["division", "position", "role"]

    def __init__(self, *args, workspace, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["division"].queryset = (
            Division.objects.filter(workspace=workspace)
        )

    def clean(self):
        cleaned_data = super().clean()

        role = cleaned_data.get("role")
        division = cleaned_data.get("division")

        if role == Membership.Role.DIVISION_HEAD and not division:
            self.add_error(
                "division",
                "Division Head harus memiliki divisi."
            )

        return cleaned_data
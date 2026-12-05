from django.contrib.auth import get_user_model
from django.http import Http404
from django.test import RequestFactory, TestCase

from .access import (
    can_manage,
    can_view,
    filter_visible,
    get_membership,
    get_workspace_and_membership,
    can_update_task,
)
from .models import (
    Division,
    Membership,
    Period,
    Task,
    Visibility,
    WorkProgram,
    Workspace,
)

User = get_user_model()


class AccessTests(TestCase):
    def setUp(self):
        owner = User.objects.create_user("owner", password="x")
        self.ws = Workspace.objects.create(name="Org", created_by=owner)
        self.div_a = Division.objects.create(workspace=self.ws, name="Acara")
        self.div_b = Division.objects.create(workspace=self.ws, name="Humas")
        self.admin = self.make_member("admin", Membership.Role.SUPER_ADMIN)
        self.exec = self.make_member("exec", Membership.Role.EXECUTIVE)
        self.head_a = self.make_member(
            "head_a", Membership.Role.DIVISION_HEAD, self.div_a
        )
        self.member_a = self.make_member("member_a", Membership.Role.MEMBER, self.div_a)
        self.member_b = self.make_member("member_b", Membership.Role.MEMBER, self.div_b)

    def make_member(self, name, role, division=None):
        user = User.objects.create_user(name, password="x")
        return Membership.objects.create(
            user=user, workspace=self.ws, role=role, division=division
        )

    def test_organization_visible_to_every_member(self):
        for m in (self.admin, self.exec, self.head_a, self.member_a, self.member_b):
            self.assertTrue(can_view(m, Visibility.ORGANIZATION))

    def test_executive_only(self):
        self.assertTrue(can_view(self.admin, Visibility.EXECUTIVE))
        self.assertTrue(can_view(self.exec, Visibility.EXECUTIVE))
        self.assertFalse(can_view(self.head_a, Visibility.EXECUTIVE))
        self.assertFalse(can_view(self.member_a, Visibility.EXECUTIVE))

    def test_division_only(self):
        a = self.div_a.pk
        self.assertTrue(can_view(self.exec, Visibility.DIVISION, a))
        self.assertTrue(can_view(self.head_a, Visibility.DIVISION, a))
        self.assertTrue(can_view(self.member_a, Visibility.DIVISION, a))
        self.assertFalse(can_view(self.member_b, Visibility.DIVISION, a))
        self.assertFalse(can_view(self.member_a, Visibility.DIVISION, None))

    def test_non_member_sees_nothing(self):
        self.assertFalse(can_view(None, Visibility.ORGANIZATION))

    def test_can_manage(self):
        self.assertTrue(can_manage(self.admin, self.div_a.pk))
        self.assertTrue(can_manage(self.exec, self.div_b.pk))
        self.assertTrue(can_manage(self.head_a, self.div_a.pk))
        self.assertFalse(can_manage(self.head_a, self.div_b.pk))
        self.assertFalse(can_manage(self.member_a, self.div_a.pk))
        self.assertFalse(can_manage(None, self.div_a.pk))

    def test_get_membership_is_per_workspace(self):
        other = Workspace.objects.create(
            name="Lain", created_by=self.member_a.user
        )
        self.assertEqual(get_membership(self.member_a.user, self.ws), self.member_a)
        self.assertIsNone(get_membership(self.member_a.user, other))

    def test_filter_visible_programs_and_tasks(self):
        period = Period.objects.create(workspace=self.ws, name="2026")
        WorkProgram.objects.create(
            period=period, name="org", visibility=Visibility.ORGANIZATION
        )
        prog_a = WorkProgram.objects.create(
            period=period,
            name="div_a",
            division=self.div_a,
            visibility=Visibility.DIVISION,
        )
        WorkProgram.objects.create(
            period=period, name="exec", visibility=Visibility.EXECUTIVE
        )
        programs = WorkProgram.objects.filter(period__workspace=self.ws)

        def names(m):
            return set(filter_visible(programs, m).values_list("name", flat=True))

        self.assertEqual(names(self.member_a), {"org", "div_a"})
        self.assertEqual(names(self.member_b), {"org"})
        self.assertEqual(names(self.exec), {"org", "div_a", "exec"})
        self.assertEqual(names(None), set())

        Task.objects.create(program=prog_a, title="t_div", visibility=Visibility.DIVISION)
        Task.objects.create(program=prog_a, title="t_org", visibility=Visibility.ORGANIZATION)
        tasks = Task.objects.filter(program__period__workspace=self.ws)

        def titles(m):
            qs = filter_visible(tasks, m, division_field="program__division")
            return set(qs.values_list("title", flat=True))

        self.assertEqual(titles(self.member_a), {"t_div", "t_org"})
        self.assertEqual(titles(self.member_b), {"t_org"})

    def test_get_workspace_and_membership(self):
        request = RequestFactory().get("/")
        request.user = self.member_a.user
        workspace, membership = get_workspace_and_membership(request, self.ws.pk)
        self.assertEqual(workspace, self.ws)
        self.assertEqual(membership, self.member_a)

        request.user = User.objects.create_user("outsider", password="x")
        with self.assertRaises(Http404):
            get_workspace_and_membership(request, self.ws.pk)

class TaskAssigneeTests(TestCase):
    def setUp(self):
        owner = User.objects.create_user("owner", password="x")
        self.ws = Workspace.objects.create(name="Org", created_by=owner)
        self.div = Division.objects.create(workspace=self.ws, name="Acara")
        period = Period.objects.create(workspace=self.ws, name="2026")
        program = WorkProgram.objects.create(
            period=period, division=self.div, name="Prog"
        )
        self.task = Task.objects.create(program=program, title="T")
        self.a = self.member("a", Membership.Role.MEMBER, self.div)
        self.b = self.member("b", Membership.Role.MEMBER, self.div)
        self.c = self.member("c", Membership.Role.MEMBER, self.div)
        self.head = self.member("head", Membership.Role.DIVISION_HEAD, self.div)

    def member(self, name, role, division=None):
        user = User.objects.create_user(name, password="x")
        return Membership.objects.create(
            user=user, workspace=self.ws, role=role, division=division
        )

    def test_task_can_have_multiple_assignees(self):
        self.task.assignees.set([self.a, self.b])
        self.assertEqual(self.task.assignees.count(), 2)
        self.assertIn(self.task, self.a.assigned_tasks.all())

    def test_task_without_assignees_is_allowed(self):
        self.assertEqual(self.task.assignees.count(), 0)

    def test_can_update_task(self):
        self.task.assignees.set([self.a, self.b])
        self.assertTrue(can_update_task(self.a, self.task))      # assignee
        self.assertTrue(can_update_task(self.b, self.task))      # assignee
        self.assertTrue(can_update_task(self.head, self.task))   # kepala divisi
        self.assertFalse(can_update_task(self.c, self.task))     # bukan assignee
        self.assertFalse(can_update_task(None, self.task))

    def test_membership_from_other_workspace_cannot_update(self):
        other_owner = User.objects.create_user("o2", password="x")
        other_ws = Workspace.objects.create(name="Lain", created_by=other_owner)
        outsider = Membership.objects.create(
            user=other_owner, workspace=other_ws, role=Membership.Role.SUPER_ADMIN
        )
        self.assertFalse(can_update_task(outsider, self.task))
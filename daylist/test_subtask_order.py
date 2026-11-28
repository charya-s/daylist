from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils.timezone import now
from .models import Task, Subtask
from .folder_templates import task_snapshot
from .recurrence import complete_task


class SubtaskOrderTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(username="owner")
        self.client.force_login(self.owner)
        self.task = Task.objects.create(owner=self.owner, title="Task", due=date(2026, 12, 1), repeat="daily")
        self.a = Subtask.objects.create(task=self.task, title="First")
        self.b = Subtask.objects.create(task=self.task, title="Second", done=True)
        self.c = Subtask.objects.create(task=self.task, title="Third", due=date(2026, 12, 2))
        self.url = reverse("all") + "?task=" + str(self.task.pk)

    def reorder(self, ids, task=None):
        return self.client.post(self.url, {"action": "reorder-steps", "task_id": (task or self.task).pk, "order": ids})

    def test_order_persists_with_completed_steps_and_metadata(self):
        ids = [self.c.pk, self.a.pk, self.b.pk]
        response = self.reorder(ids)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(list(self.task.subtasks.values_list("pk", flat=True)), ids)
        page = self.client.get(response.url)
        self.assertEqual([step.pk for step, form in page.context["steps"]], ids)
        self.b.refresh_from_db(); self.c.refresh_from_db()
        self.assertTrue(self.b.done)
        self.assertEqual(self.c.due, date(2026, 12, 2))
        self.assertContains(page, 'draggable="true"')

    def test_invalid_or_stale_orders_never_partially_save(self):
        deleted = Subtask.objects.create(task=self.task, title="Trash", deleted_at=now())
        another = Task.objects.create(owner=self.owner, title="Other")
        foreign = Subtask.objects.create(task=another, title="Other step")
        for ids in ([self.a.pk], [self.a.pk, self.a.pk, self.c.pk], [self.a.pk, self.b.pk, deleted.pk],
                    [self.a.pk, self.b.pk, foreign.pk], [self.a.pk, self.b.pk, "invalid"]):
            with self.subTest(ids=ids):
                self.assertEqual(self.reorder(ids).status_code, 400)
                self.assertEqual(list(self.task.subtasks.values_list("position", flat=True)), [0, 0, 0, 0])

    def test_cannot_reorder_another_accounts_task(self):
        other = get_user_model().objects.create_user(username="other")
        private = Task.objects.create(owner=other, title="Private")
        self.assertEqual(self.reorder([], task=private).status_code, 404)

    def test_new_subtasks_append_and_deleted_steps_are_not_required(self):
        self.c.deleted_at = now(); self.c.save()
        self.assertEqual(self.reorder([self.b.pk, self.a.pk]).status_code, 302)
        self.client.post(self.url, {"action": "add-step", "task_id": self.task.pk, "new-step-title": "New"})
        self.assertEqual(list(self.task.subtasks.filter(deleted_at__isnull=True).values_list("title", flat=True)), ["Second", "First", "New"])

    def test_templates_and_repeating_tasks_keep_subtask_order(self):
        self.reorder([self.c.pk, self.b.pk, self.a.pk])
        expected = ["Third", "Second", "First"]
        self.assertEqual(task_snapshot(self.task)["subtasks"], expected)
        complete_task(self.task, date(2026, 12, 1))
        self.task.refresh_from_db()
        self.assertEqual(list(self.task.next_occurrence.subtasks.values_list("title", flat=True)), expected)

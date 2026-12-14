from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils.timezone import localdate, now

from .models import KanbanHeading, Task, TaskList, TaskListTemplate


class KanbanTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username="boardowner")
        cls.other = get_user_model().objects.create_user(username="otherowner")
        cls.folder = TaskList.objects.create(owner=cls.owner, name="Project", layout=TaskList.Layout.KANBAN)
        cls.list_folder = TaskList.objects.create(owner=cls.owner, name="Regular list")
        cls.task = Task.objects.create(owner=cls.owner, task_list=cls.folder, title="Ship work")

    def setUp(self):
        self.client.force_login(self.owner)
        self.board_url = reverse("task-list", args=[self.folder.pk])

    def move(self, status, task=None, url=None):
        return self.client.post(url or self.board_url, {
            "action": "set-kanban", "task_id": (task or self.task).pk, "kanban_status": status,
        })

    def test_board_groups_owned_tasks_and_search_includes_done(self):
        doing = Task.objects.create(owner=self.owner, task_list=self.folder, title="Plan", in_progress=True)
        done = Task.objects.create(owner=self.owner, task_list=self.folder, title="Finished draft", done=True)
        Task.objects.create(owner=self.owner, task_list=self.folder, title="Trashed", deleted_at=now())
        Task.objects.create(owner=self.other, task_list=self.folder, title="Private")
        response = self.client.get(self.board_url)
        self.assertEqual({column["key"]: column["tasks"] for column in response.context["board_columns"]},
                         {"todo": [self.task], "doing": [doing], "done": [done]})
        self.assertFalse(response.context["can_reorder"])
        search = self.client.get(self.board_url, {"q": "draft", "task": done.pk})
        self.assertEqual(search.context["selected"], done)
        self.assertEqual(search.context["result_count"], 1)

    def test_create_and_switch_folder_layout(self):
        created = self.client.post(reverse("all"), {
            "action": "add-list", "new-list-name": "New board", "new-list-layout": "kanban",
        }, follow=True)
        self.assertTrue(created.context["kanban"])
        self.assertEqual(self.list_folder.layout, TaskList.Layout.LIST)
        self.move("doing")
        done = Task.objects.create(owner=self.owner, task_list=self.folder, title="Finished", done=True)
        changed = self.client.post(f"{self.board_url}?task={done.pk}", {
            "action": "layout-list", "layout": "list",
        }, follow=True)
        self.assertFalse(changed.context["kanban"])
        self.assertIsNone(changed.context["selected"])
        self.assertEqual(changed.context["folder_tasks"], [self.task])
        self.client.post(self.board_url, {"action": "layout-list", "layout": "kanban"})
        self.task.refresh_from_db()
        self.assertEqual(self.task.kanban_status, Task.KanbanStatus.DOING)

    def test_done_uses_completion_and_reopens_to_the_chosen_column(self):
        due = localdate()
        Task.objects.filter(pk=self.task.pk).update(repeat="daily", due=due, flagged=True, matrix_quadrant="do")
        self.assertEqual(self.move("doing").status_code, 302)
        self.assertEqual(self.move("done").status_code, 302)
        self.assertEqual(self.move("done").status_code, 302)
        self.task.refresh_from_db()
        self.assertTrue(self.task.done)
        self.assertTrue(self.task.flagged)
        self.assertEqual(self.task.due, due)
        self.assertEqual(self.task.matrix_quadrant, "do")
        self.assertEqual(self.task.next_occurrence.kanban_status, Task.KanbanStatus.TODO)
        self.assertEqual(Task.objects.filter(title=self.task.title).count(), 2)
        self.assertContains(self.client.get(reverse("completed")), self.task.title)
        self.assertEqual(self.move("todo").status_code, 302)
        self.task.refresh_from_db()
        self.assertFalse(self.task.done)
        self.assertEqual(self.task.kanban_status, Task.KanbanStatus.TODO)

    def test_rejects_foreign_tasks_and_invalid_moves(self):
        foreign = Task.objects.create(owner=self.other, task_list=self.folder, title="Private")
        outside = Task.objects.create(owner=self.owner, task_list=self.list_folder, title="Outside")
        for task in (foreign, outside):
            self.assertEqual(self.move("done", task).status_code, 404)
        self.assertEqual(self.move("invalid").status_code, 400)
        self.assertEqual(self.move("done", url=reverse("all")).status_code, 400)
        self.task.refresh_from_db()
        self.assertEqual(self.task.kanban_status, Task.KanbanStatus.TODO)

    def test_add_cards_in_each_column_without_opening_task_details(self):
        for column in Task.KanbanStatus.values:
            with self.subTest(column=column):
                response = self.client.post(self.board_url, {
                    "action": "add", "column": column, "title": f"New {column}", "due": localdate().isoformat(),
                }, follow=True)
                self.assertIsNone(response.context["selected"])
                task = Task.objects.get(owner=self.owner, task_list=self.folder, title=f"New {column}")
                self.assertEqual(task.kanban_status, column)
                self.assertEqual(task.due, localdate())
        self.assertNotContains(response, 'id="quick-title"')
        self.assertEqual(self.client.post(self.board_url, {"action": "add", "column": "other", "title": "Invalid"}).status_code, 400)
        invalid = self.client.post(self.board_url, {"action": "add", "column": "doing", "title": " "})
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual([item["key"] for item in invalid.context["board_columns"] if item["quick_form"].errors], ["doing"])

    def test_task_template_can_be_added_to_done_with_its_subtasks(self):
        preset = TaskListTemplate.objects.create(owner=self.owner, kind=TaskListTemplate.Kind.TASK, name="Routine",
                                                 tasks=[{"title": "Routine task", "subtasks": ["Review it"]}])
        response = self.client.post(self.board_url, {
            "action": "add-task-template", "column": "done", "task_template": preset.pk,
        }, follow=True)
        task = Task.objects.get(owner=self.owner, task_list=self.folder, title="Routine task")
        self.assertTrue(task.done)
        self.assertEqual(task.subtasks.get().title, "Review it")
        self.assertIsNone(response.context["selected"])

    def test_renamed_column_is_local_to_folder_and_updates_move_choices(self):
        second_board = TaskList.objects.create(owner=self.owner, name="Another board", layout=TaskList.Layout.KANBAN)
        payload = {"action": "rename-column", "column": "todo", "column-todo-name": "  Backlog  "}
        response = self.client.post(f"{self.board_url}?task={self.task.pk}", payload, follow=True)
        self.assertEqual(response.context["selected"], self.task)
        self.assertEqual(response.context["board_columns"][0]["title"], "Backlog")
        self.assertEqual(dict(response.context["board_choices"])["todo"], "Backlog")
        self.assertEqual(response.context["board_columns"][0]["tasks"], [self.task])
        other_board = self.client.get(reverse("task-list", args=[second_board.pk]))
        self.assertEqual(other_board.context["board_columns"][0]["title"], "To-do")
        invalid = self.client.post(self.board_url, {**payload, "column-todo-name": " "})
        self.assertEqual(invalid.status_code, 400)
        self.assertTrue(invalid.context["board_columns"][0]["title_form"].errors)
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(self.board_url, payload).status_code, 404)
        self.assertEqual(KanbanHeading.objects.get(folder=self.folder, column="todo").name, "Backlog")

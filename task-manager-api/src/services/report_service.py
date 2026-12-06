"""Relatórios de produtividade: agregações sobre tasks, usuários e categorias."""
from datetime import timedelta

from src.errors import NotFoundError
from src.models import Category, Task, User
from src.models.task import HIGH_PRIORITY_MAX, PRIORITY_LABELS, STATUS_DONE, completion_rate
from src.utils.clock import utc_now

RECENT_ACTIVITY_DAYS = 7


class ReportService:
    def summary(self):
        now = utc_now()
        since = now - timedelta(days=RECENT_ACTIVITY_DAYS)
        by_priority = Task.count_by_priority()
        overdue_tasks = Task.list_overdue(now)
        totals = Task.totals_by_user()

        user_stats = []
        for user in User.list_all():
            total, completed = totals.get(user.id, (0, 0))
            user_stats.append({
                "user_id": user.id,
                "user_name": user.name,
                "total_tasks": total,
                "completed_tasks": completed,
                "completion_rate": completion_rate(completed, total),
            })

        return {
            "generated_at": str(now),
            "overview": {
                "total_tasks": Task.count(),
                "total_users": User.count(),
                "total_categories": Category.count(),
            },
            "tasks_by_status": Task.count_by_status(),
            "tasks_by_priority": {label: by_priority[p] for p, label in PRIORITY_LABELS.items()},
            "overdue": {
                "count": len(overdue_tasks),
                "tasks": [
                    {
                        "id": task.id,
                        "title": task.title,
                        "due_date": str(task.due_date),
                        "days_overdue": (now - task.due_date).days,
                    }
                    for task in overdue_tasks
                ],
            },
            "recent_activity": {
                "tasks_created_last_7_days": Task.count_where(Task.created_at >= since),
                "tasks_completed_last_7_days": Task.count_where(Task.status == STATUS_DONE, Task.updated_at >= since),
            },
            "user_productivity": user_stats,
        }

    def user_report(self, user_id):
        user = User.find_by_id(user_id)
        if user is None:
            raise NotFoundError("Usuário não encontrado")

        by_status = Task.count_by_status(user_id=user_id)
        total = Task.count_where(Task.user_id == user_id)
        return {
            "user": {"id": user.id, "name": user.name, "email": user.email},
            "statistics": {
                "total_tasks": total,
                "done": by_status["done"],
                "pending": by_status["pending"],
                "in_progress": by_status["in_progress"],
                "cancelled": by_status["cancelled"],
                "overdue": Task.count_where(Task.user_id == user_id, Task.overdue_condition(utc_now())),
                "high_priority": Task.count_where(Task.user_id == user_id, Task.priority <= HIGH_PRIORITY_MAX),
                "completion_rate": completion_rate(by_status["done"], total),
            },
        }

    @staticmethod
    def task_stats():
        by_status = Task.count_by_status()
        total = Task.count()
        return {
            "total": total,
            **by_status,
            "overdue": Task.count_where(Task.overdue_condition(utc_now())),
            "completion_rate": completion_rate(by_status["done"], total),
        }

    @staticmethod
    def categories_with_task_count():
        counts = Task.count_by_category()
        return [{**category.to_dict(), "task_count": counts.get(category.id, 0)} for category in Category.list_all()]

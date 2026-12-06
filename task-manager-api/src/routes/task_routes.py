from flask import Blueprint


def create_task_routes(controller, require_admin):
    bp = Blueprint("tasks", __name__)
    bp.get("/tasks")(controller.list_tasks)
    bp.get("/tasks/<int:task_id>")(controller.get_task)
    bp.post("/tasks")(controller.create_task)
    bp.put("/tasks/<int:task_id>")(controller.update_task)
    bp.delete("/tasks/<int:task_id>")(require_admin(controller.delete_task))
    bp.get("/tasks/search")(controller.search_tasks)
    bp.get("/tasks/stats")(controller.task_stats)
    return bp

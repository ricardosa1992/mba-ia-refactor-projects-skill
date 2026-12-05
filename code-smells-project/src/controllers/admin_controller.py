from flask import jsonify


class AdminController:
    def __init__(self, admin_service):
        self.admin_service = admin_service

    def reset_database(self):
        self.admin_service.resetar_banco()
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

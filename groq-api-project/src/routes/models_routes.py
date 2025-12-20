from src.controllers.models_controller import ModelsController


def set_models_routes(app):
    """Set up routes for models endpoints"""
    models_controller = ModelsController()
    app.add_url_rule('/api/models', 'get_models', models_controller.get_models, methods=['GET'])

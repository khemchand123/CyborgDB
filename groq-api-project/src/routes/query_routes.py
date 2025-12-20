from src.controllers.query_controller import QueryController


def set_query_routes(app):
    """Set up routes for query endpoints"""
    query_controller = QueryController()
    app.add_url_rule('/api/query', 'execute_query', query_controller.execute_query, methods=['POST'])
    app.add_url_rule('/api/query/stream', 'execute_query_stream', query_controller.execute_query_stream, methods=['POST'])

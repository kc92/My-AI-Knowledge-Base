"""
Router for directing queries to appropriate handlers.
"""

class QueryRouter:
    """Routes queries to specialized handlers."""

    def __init__(self):
        self.technical_handler = None
        self.sales_handler = None
        self.general_handler = None

    def route(self, query: str) -> str:
        """Route query to appropriate handler."""
        query_lower = query.lower()

        if "technical" in query_lower or "password" in query_lower:
            return self._handle_technical(query)
        elif "price" in query_lower or "buy" in query_lower:
            return self._handle_sales(query)
        else:
            return self._handle_general(query)

    def _handle_technical(self, query: str) -> str:
        return f"Technical support: {query}"

    def _handle_sales(self, query: str) -> str:
        return f"Sales team: {query}"

    def _handle_general(self, query: str) -> str:
        return f"General support: {query}"

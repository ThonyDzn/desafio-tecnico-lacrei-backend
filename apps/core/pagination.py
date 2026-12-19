"""
Custom pagination classes for the API.
"""

from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """
    Standard pagination with configurable page size and maximum limit.
    """

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100

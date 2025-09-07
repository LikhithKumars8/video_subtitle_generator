"""Utility functions for API responses and exceptions."""

from rest_framework.response import Response
from rest_framework import status
from typing import Dict, Any, Optional


def success_response(data: Any = None, message: str = "Success", status_code: int = status.HTTP_200_OK) -> Response:
    """Create a standardized success response.
    
    Args:
        data: Response data.
        message: Success message.
        status_code: HTTP status code.
        
    Returns:
        Standardized Response object.
    """
    response_data = {
        "status": "success",
        "message": message,
    }
    
    if data is not None:
        response_data["data"] = data
    
    return Response(response_data, status=status_code)


def error_response(message: str = "Error", errors: Any = None, status_code: int = status.HTTP_400_BAD_REQUEST) -> Response:
    """Create a standardized error response.
    
    Args:
        message: Error message.
        errors: Detailed error information.
        status_code: HTTP status code.
        
    Returns:
        Standardized Response object.
    """
    response_data = {
        "status": "error",
        "message": message,
    }
    
    if errors is not None:
        response_data["errors"] = errors
    
    return Response(response_data, status=status_code)


def paginated_response(data: Dict[str, Any], message: str = "Success") -> Response:
    """Create a standardized paginated response.
    
    Args:
        data: Paginated data from a paginator.
        message: Success message.
        
    Returns:
        Standardized Response object with pagination information.
    """
    return Response({
        "status": "success",
        "message": message,
        "data": data["results"],
        "pagination": {
            "count": data["count"],
            "next": data["next"],
            "previous": data["previous"],
        }
    }, status=status.HTTP_200_OK)
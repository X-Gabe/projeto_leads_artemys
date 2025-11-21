"""Error Handler Service for centralized error management"""
import logging
from typing import Dict, Any, Tuple
from flask import jsonify

logger = logging.getLogger(__name__)

class ErrorHandler:
    """Centralized error handling for the application"""
    
    @staticmethod
    def handle_error(error_code: str, message: str, status_code: int = 400, 
                    details: Dict[str, Any] = None) -> Tuple[Dict, int]:
        """
        Handle application errors with consistent format
        
        Args:
            error_code: Machine-readable error code
            message: Human-readable error message
            status_code: HTTP status code
            details: Additional error details
            
        Returns:
            Tuple of (response_dict, status_code)
        """
        response = {
            'success': False,
            'error': {
                'code': error_code,
                'message': message,
                'details': details or {}
            }
        }
        
        logger.error(f"Error {error_code}: {message}", extra={'details': details})
        return response, status_code
    
    @staticmethod
    def handle_validation_error(field: str, message: str) -> Tuple[Dict, int]:
        """Handle validation errors"""
        return ErrorHandler.handle_error(
            'VALIDATION_ERROR',
            f'Validation failed for {field}',
            400,
            {'field': field, 'message': message}
        )
    
    @staticmethod
    def handle_auth_error(message: str = 'Unauthorized') -> Tuple[Dict, int]:
        """Handle authentication errors"""
        return ErrorHandler.handle_error('AUTH_ERROR', message, 401)
    
    @staticmethod
    def handle_permission_error(message: str = 'Permission denied') -> Tuple[Dict, int]:
        """Handle permission errors"""
        return ErrorHandler.handle_error('PERMISSION_ERROR', message, 403)
    
    @staticmethod
    def handle_not_found(resource: str) -> Tuple[Dict, int]:
        """Handle resource not found errors"""
        return ErrorHandler.handle_error(
            'NOT_FOUND',
            f'{resource} not found',
            404
        )
    
    @staticmethod
    def handle_server_error(error: Exception, context: str = '') -> Tuple[Dict, int]:
        """Handle server errors with logging"""
        logger.exception(f"Server error in {context}: {str(error)}")
        return ErrorHandler.handle_error(
            'SERVER_ERROR',
            'An unexpected error occurred',
            500,
            {'type': type(error).__name__}
        )

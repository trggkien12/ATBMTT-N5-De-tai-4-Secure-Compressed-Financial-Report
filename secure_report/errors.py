class SecureReportError(Exception):
    """Base exception for secure financial report processing."""


class IntegrityError(SecureReportError):
    """Raised when ciphertext, metadata, compressed file, or hash is invalid."""


class ReplayDetectedError(SecureReportError):
    """Raised when a package_id/message_id has already been processed."""


class UnauthorizedReceiverError(SecureReportError):
    """Raised when the current receiver is not allowed to open the package."""


class KeyErrorSecure(SecureReportError):
    """Raised when the AES key is missing or invalid."""

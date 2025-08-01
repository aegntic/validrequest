"""
AEGNT Exception Classes
"""

class AEGNTError(Exception):
    """Base exception for AEGNT framework"""
    pass

class ValidationError(AEGNTError):
    """Raised when validation fails"""
    pass

class DeploymentError(AEGNTError):
    """Raised when deployment fails"""
    pass

class AgentError(AEGNTError):
    """Raised when an agent encounters an error"""
    pass

class CommunicationError(AEGNTError):
    """Raised when inter-agent communication fails"""
    pass

class HillmVetoError(AEGNTError):
    """Raised when HILLM supervisor vetoes an operation"""
    pass
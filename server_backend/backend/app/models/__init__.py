# Models package
from .case import Case
from .ai_analysis import AIAnalysis
from .origin import MediaOriginIntelligence
from .model_registry import AIModelRegistry
from .timeline import MediaTimelineEvent
from .external_origin import ExternalOriginEvent
from .takedown import TakedownRequest

# Import from legacy models file
import sys
import importlib.util
from pathlib import Path

models_file = Path(__file__).parent.parent / "models_legacy.py"
if models_file.exists():
    spec = importlib.util.spec_from_file_location("app.models_legacy", models_file)
    legacy_models = importlib.util.module_from_spec(spec)
    sys.modules["app.models_legacy"] = legacy_models
    spec.loader.exec_module(legacy_models)
    
    # Export models from legacy file
    Base = legacy_models.Base
    OTP = legacy_models.OTP
    User = legacy_models.User
    OTPVerification = legacy_models.OTPVerification
    Review = legacy_models.Review
    AuditLog = legacy_models.AuditLog
    
    __all__ = ["Case", "Base", "OTP", "User", "OTPVerification", "Review", "AuditLog", "AIAnalysis", "TakedownRequest"]
else:
    from app.database import Base
    __all__ = ["Case", "Base", "AIAnalysis", "TakedownRequest"]

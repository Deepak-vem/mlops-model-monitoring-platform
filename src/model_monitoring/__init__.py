"""MLOps Model Monitoring Platform."""
from .core import MonitorReport, mean, missing_rate, monitor, population_stability_index

__version__ = "1.0.0"
__all__ = ["MonitorReport", "mean", "missing_rate", "monitor", "population_stability_index", "__version__"]

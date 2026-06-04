"""Alias to the latest supported simple repository API version.

Code that constructs project pages or files without caring about the specific
API version should import from here; updating this module is the single point
at which a new version is opted into across the codebase.
"""

from .v1_1 import File as File
from .v1_1 import ProjectDetail as ProjectDetail

__all__ = ["File", "ProjectDetail"]

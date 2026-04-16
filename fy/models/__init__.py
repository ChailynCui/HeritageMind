"""
Import all ORM model classes so SQLAlchemy can resolve relationship() targets.

This module is intentionally import-side-effectful: importing `models` ensures
all mapped classes are registered in the declarative registry.
"""

from models.corrections import Correction
from models.favorites import Favorite
from models.generated_contents import GeneratedContent
from models.project_timeline import ProjectTimeline
from models.project_views import ProjectView
from models.projects import Project
from models.stories import Story
from models.users import User

__all__ = [
    "User",
    "Project",
    "Favorite",
    "GeneratedContent",
    "Correction",
    "Story",
    "ProjectView",
    "ProjectTimeline",
]

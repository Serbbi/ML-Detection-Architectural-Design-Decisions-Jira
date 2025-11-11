"""
This file contains the model for the issues present in the database.
"""

from sqlalchemy import Column, String, Boolean
from database import Base

class Issue(Base):
    __tablename__ = "issues_labeled"

    id = Column(String, primary_key=True, index=True)
    key = Column(String)
    summary = Column(String)
    description = Column(String)
    existence = Column(Boolean)
    property = Column(Boolean)
    executive = Column(Boolean)
    has_add = Column(Boolean)
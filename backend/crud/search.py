"""
This file contains the SearchController class which is responsible for searching issues based on keywords.
"""

from crud.controller import Controller
from models.issue import Issue

class SearchController(Controller):
    def search(self, query: str, page: int):
        keywords = query.split(" ")
        offset = (page - 1) * 10
        if "AND" in keywords:
            keywords.remove("AND")
            issues = self.db.query(Issue).filter(
            *[Issue.summary.ilike(f"%{keyword}%") | Issue.description.ilike(f"%{keyword}%") for keyword in keywords]
            ).order_by(Issue.id).limit(10).offset(offset).execution_options(timeout=30).all()
        else:
            issues = self.db.query(Issue).filter(
            Issue.summary.ilike(f"%{'%'.join(keywords)}%") | Issue.description.ilike(f"%{'%'.join(keywords)}%")
            ).order_by(Issue.id).limit(10).offset(offset).execution_options(timeout=30).all()
        return issues
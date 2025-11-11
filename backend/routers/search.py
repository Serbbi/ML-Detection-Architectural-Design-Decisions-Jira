"""
This file contains the router for the search endpoint.
"""

from fastapi import APIRouter, Depends
from typing import Union
from crud.search import SearchController

router = APIRouter(
    prefix="/search"
)

@router.get("/")
async def search_keywords(query: Union[str, None] = None,
                          page_query: Union[int, None] = 1,
                          controller: SearchController = Depends(SearchController)):
    """
    This function is the router for the search endpoint. It takes in a query and a page number and returns a list of search results.
    It alsso has some checks to ensure that the page number is valid and that the query is not None.
    """
    if query is None:
        return []
    if page_query is None or page_query < 1:
        page_query = 1
    return controller.search(query, page_query)
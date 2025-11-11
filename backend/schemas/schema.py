"""
This module contains the schema for the issue object as received from the frontend.
"""

from typing import Optional
from bson import ObjectId as BsonObjectId
from pydantic import BaseModel, Field


# Needed to validate MongoDB ObjectId to ensure that it is
# valid. This validator is needed because python does not
# support MongoDB ObjectId natively.
class MongoObjectId(BsonObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not BsonObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return str(v)


# Fields
class Fields(BaseModel):
    description: str = Field(..., description="Description of the issue")
    summary: str = Field(..., description="Summary of the issue")


# Issue
class IssueSchema(BaseModel):
    id: Optional[MongoObjectId] = Field(None, description="MongoDB ObjectId", alias="mbID")
    expand: Optional[str] = Field(None, description="CSV list of expandable fields")
    id: str = Field(..., description="ID of the issue")
    self: Optional[str] = Field(None, description="Link to the issue")
    key: Optional[str] = Field(None, description="Key of the issue")
    fields: Fields = Field(..., description="Fields associated with the issue")

    class Config:
        json_encoders = {BsonObjectId: str}
        populate_by_name = True
        


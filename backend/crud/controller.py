"""
This file contains the Controller class which is used to create an instance of the database session.
It serves as a base class for all the CRUD classes.
"""

from fastapi import Depends
from sqlalchemy.orm import Session
from dependencies import get_db

class Controller:
  def __init__(self, db: Session = Depends(get_db)):
    self.db = db
# Backend README

## Project Overview

This is the backend service for the Group 1 Project. It provides the necessary APIs and database interactions to support the frontend application.

## Technologies Used

- FastAPI
- PostgreSQL
- SQLAlchemy

## Getting Started

### Prerequisites

- Python

## API Documentation

- **POST /issue: Send a list of issues for prediction

- **GET /search?query=?&page_query=?: Query the database for issues containig keywords

### Error Handling

All API responses include a status code and a message. In case of errors, an error message will be provided.

## Testing

We use `pytest` for testing our backend service. All endpoints have corresponding tests.

## Code Style

We use `pylint` to ensure code quality and maintain a consistent coding style across the project. 
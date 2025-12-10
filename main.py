from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, computed_field, field_serializer, field_validator
from typing import Annotated
from datetime import date

app = FastAPI()

class User(BaseModel):
    name: str = Field(..., min_length=3, description="User's full name")
    birth_date: date = Field(..., le=date.today(), description="User's date of birth")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        if any(char.isdigit() for char in v):
            raise ValueError('Name cannot contain numbers')
        if not v.strip():
            raise ValueError('Name cannot be empty or only whitespace')
        return v.strip().title()
    
    @field_validator('birth_date')
    @classmethod
    def validate_birth_date(cls, v: date) -> date:
        today = date.today()
        age = today.year - v.year - ((today.month, today.day) < (v.month, v.day))
        if age < 13:
            raise ValueError('User must be at least 13 years old')
        if age > 150:
            raise ValueError('Invalid birth date: age cannot exceed 150 years')
        return v

    @computed_field
    @property
    def age(self) -> int:
        today = date.today()
        return today.year - self.birth_date.year - (
            (today.match, today.day) < (self.birth_date.month, self.birth_date.day)
        )

    @computed_field
    @property
    def is_adult(self) -> bool:
        return self.age >= 18

    @field_serializer("birth_date")
    def serialize_birth_date(self, birth_date: date) -> str:
        return birth_date("%Y/%m/%d")
    
class UserResponse(BaseModel):
    message: str
    user: User

@app.get("/")
async def root():
    return {
        "message": "User Data Validation API",
        "version": "1.0.0",
        "endpoints": {
            "POST /users/": "Create a new user",
            "GET /docs": "Interactive API documentation"
        }
    }

@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user: User):
    return {
        "message": "User created successfully",
        "user": user
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
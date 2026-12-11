from pydantic import BaseModel, ConfigDict, Field
class Credentials(BaseModel):
    username: str = Field(min_length=3, max_length=64, pattern=r'^[a-zA-Z0-9_]+$')
    password: str = Field(min_length=12, max_length=128)
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'
class TaskIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    title: str = Field(min_length=1, max_length=200)
    completed: bool = False
class TaskOut(TaskIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

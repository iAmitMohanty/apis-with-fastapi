from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import FastAPI, Depends, Query, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db import get_db, User
from app.schemas import Credentials, UserOut, Token, TaskIn, TaskOut
from app import service, repository, security
@asynccontextmanager
async def lifespan(app):
    security.secret()
    yield
app = FastAPI(title='Task Management API', version='1.0.0', description='Authenticated, owner-scoped task management.', lifespan=lifespan)
DB = Annotated[Session, Depends(get_db)]
bearer = HTTPBearer(auto_error=False)
def current_user(db: DB, auth: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    if auth is None: raise security.unauthorized()
    user = db.get(User, security.decode(auth.credentials))
    if user is None: raise security.unauthorized()
    return user.id
Owner = Annotated[int, Depends(current_user)]
@app.get('/health', tags=['health'])
def health(): return {'status':'ok'}
@app.get('/ready', tags=['health'])
def ready(db: DB):
    db.execute(text('SELECT 1')); return {'status':'ready'}
@app.post('/v1/auth/register', response_model=UserOut, status_code=201, tags=['auth'], responses={409:{'description':'Duplicate username'}})
def register(data: Credentials, db: DB): return service.register(db, data)
@app.post('/v1/auth/login', response_model=Token, tags=['auth'], responses={401:{'description':'Invalid credentials'}})
def login(data: Credentials, db: DB): return service.login(db, data)
@app.get('/v1/tasks', response_model=list[TaskOut], tags=['tasks'])
def list_tasks(db: DB, owner: Owner, offset: Annotated[int, Query(ge=0)]=0, limit: Annotated[int, Query(ge=1, le=100)]=20): return repository.tasks(db, owner, offset, limit)
@app.post('/v1/tasks', response_model=TaskOut, status_code=201, tags=['tasks'])
def create(data: TaskIn, db: DB, owner: Owner): return service.create_task(db, owner, data)
@app.get('/v1/tasks/{task_id}', response_model=TaskOut, tags=['tasks'])
def read(task_id: int, db: DB, owner: Owner): return service.get_task(db, owner, task_id)
@app.put('/v1/tasks/{task_id}', response_model=TaskOut, tags=['tasks'])
def replace(task_id: int, data: TaskIn, db: DB, owner: Owner): return service.replace_task(db, owner, task_id, data)
@app.delete('/v1/tasks/{task_id}', status_code=204, tags=['tasks'])
def delete(task_id: int, db: DB, owner: Owner):
    service.delete_task(db, owner, task_id); return Response(status_code=204)

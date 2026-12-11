from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from app.db import User, Task
from app import repository as repo, security

def register(db, data):
    user = User(username=data.username, password_hash=security.hasher.hash(data.password))
    db.add(user)
    try: db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Username already exists')
    return user
def login(db, data):
    user = repo.user_by_name(db, data.username)
    valid = security.verify(data.password, user.password_hash if user else security.DUMMY)
    if not user or not valid: raise security.unauthorized()
    return {'access_token': security.issue(user.id)}
def get_task(db, owner, task_id):
    task = repo.owned_task(db, owner, task_id)
    if task is None: raise HTTPException(404, 'Task not found')
    return task
def create_task(db, owner, data):
    task = Task(owner_id=owner, **data.model_dump())
    db.add(task); db.commit()
    return task
def replace_task(db, owner, task_id, data):
    task = get_task(db, owner, task_id)
    for key, value in data.model_dump().items(): setattr(task, key, value)
    db.commit(); return task
def delete_task(db, owner, task_id):
    db.delete(get_task(db, owner, task_id)); db.commit()

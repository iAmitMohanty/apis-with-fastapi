from sqlalchemy import select
from app.db import User, Task

def user_by_name(db, name):
    return db.scalar(select(User).where(User.username == name))
def owned_task(db, owner, task_id):
    return db.scalar(select(Task).where(Task.id == task_id, Task.owner_id == owner))
def tasks(db, owner, offset, limit):
    return db.scalars(select(Task).where(Task.owner_id == owner).order_by(Task.id).offset(offset).limit(limit)).all()

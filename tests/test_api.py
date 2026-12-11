import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db import Base, get_db
from app.main import app
@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('JWT_SECRET', 'test-only-secret-' * 4)
    engine = create_engine('sqlite://', connect_args={'check_same_thread':False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    def db():
        with sessionmaker(bind=engine)() as session: yield session
    app.dependency_overrides[get_db] = db
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear(); engine.dispose()
def auth(c, name='alice'):
    data = {'username':name,'password':'long-password-123'}
    assert c.post('/v1/auth/register',json=data).status_code == 201
    r = c.post('/v1/auth/login',json=data)
    assert r.status_code == 200
    return {'Authorization':'Bearer '+r.json()['access_token']}
def test_crud(client):
    h = auth(client)
    r = client.post('/v1/tasks',headers=h,json={'title':'Test'})
    assert r.status_code == 201
    url = '/v1/tasks/'+str(r.json()['id'])
    assert client.get(url,headers=h).json()['title']=='Test'
    assert len(client.get('/v1/tasks',headers=h).json())==1
    assert client.put(url,headers=h,json={'title':'Done','completed':True}).json()['completed']
    assert client.delete(url,headers=h).status_code==204
    assert client.get(url,headers=h).status_code==404
def test_isolation(client):
    a,b=auth(client),auth(client,'bob')
    task=client.post('/v1/tasks',headers=a,json={'title':'Private'}).json()
    url='/v1/tasks/'+str(task['id'])
    assert client.get('/v1/tasks',headers=b).json()==[]
    assert client.get(url,headers=b).status_code==404
    assert client.put(url,headers=b,json={'title':'No'}).status_code==404
    assert client.delete(url,headers=b).status_code==404
def test_validation(client):
    h=auth(client)
    assert client.post('/v1/tasks',headers=h,json={'title':' '}).status_code==422
    assert client.get('/v1/tasks?limit=101',headers=h).status_code==422
    assert client.get('/v1/tasks').status_code==401
    assert client.get('/v1/tasks',headers={'Authorization':'Bearer invalid'}).status_code==401
def test_auth(client):
    auth(client)
    data={'username':'alice','password':'long-password-123'}
    assert client.post('/v1/auth/register',json=data).status_code==409
    assert client.post('/v1/auth/login',json={**data,'password':'wrong-password-123'}).status_code==401
    assert client.get('/health').status_code==200
    assert client.get('/ready').status_code==200

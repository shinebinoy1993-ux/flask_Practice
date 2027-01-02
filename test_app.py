
import pytest
from app import app, mongo
from bson.objectid import ObjectId


@pytest.fixture
def client():
    app.config["TESTING"] = True

    # Close the existing MongoDB connection
    mongo.cx.close()

    # Initialize an isolated local test database
    app.config["MONGO_URI"] = "mongodb://localhost:27018/test_student_db"
    mongo.init_app(app)

    client = app.test_client()

    # Setup test data
    with app.app_context():
        mongo.db.students.delete_many({})
        mongo.db.students.insert_one({
            "_id": ObjectId("66fddff25f4b5f6a0a123456"),
            "name": "Test Student",
            "email": "test@student.com",
            "course": "Flask"
        })

    yield client

    # Cleanup test database
    with app.app_context():
        mongo.cx.drop_database("test_student_db")
        mongo.cx.close()


def test_home_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b"Wrong Student" in response.data


def test_add_student(client):
    data = {
        "name": "New User",
        "email": "new@user.com",
        "course": "Python"
    }
    response = client.post('/add', data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"New User" in response.data


def test_update_student(client):
    student_id = "66fddff25f4b5f6a0a123456"
    data = {
        "name": "Updated Name",
        "email": "updated@student.com",
        "course": "Updated Course"
    }
    response = client.post(
        f'/update/{student_id}',
        data=data,
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Updated Name" in response.data


def test_delete_student(client):
    with app.app_context():
        student_id = mongo.db.students.insert_one({
            "name": "Temp User",
            "email": "temp@user.com",
            "course": "Temp Course"
        }).inserted_id

    response = client.get(
        f'/delete/{student_id}',
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Temp User" not in response.data

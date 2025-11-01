# Student Management REST API

A RESTful API for managing student records built with Flask and SQLite.

## Features

- CRUD operations for student records
- SQLite database with SQLAlchemy ORM
- Input validation and error handling
- RESTful endpoints
- JSON responses

## Prerequisites

- Python 3.8+
- pip (Python package manager)

## Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd studentmgt
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Initialize the database:
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```

## Running the Application

```bash
python app.py
```

The API will be available at `http://127.0.0.1:5000`

## API Endpoints

### Get All Students
- **URL:** `/api/students`
- **Method:** `GET`
- **Response:** List of all students

### Get Single Student
- **URL:** `/api/students/<int:student_id>`
- **Method:** `GET`
- **Response:** Student details

### Create Student
- **URL:** `/api/students`
- **Method:** `POST`
- **Body:**
  ```json
  {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "1234567890",
    "address": "123 Main St"
  }
  ```
- **Response:** Created student details

### Update Student
- **URL:** `/api/students/<int:student_id>`
- **Method:** `PUT`
- **Body:** (Fields to update)
- **Response:** Updated student details

### Delete Student
- **URL:** `/api/students/<int:student_id>`
- **Method:** `DELETE`
- **Response:** Success message

## Testing the API

You can use tools like [Postman](https://www.postman.com/) or `curl` to test the API endpoints.

Example with `curl`:

```bash
# Get all students
curl http://127.0.0.1:5000/api/students

# Create a new student
curl -X POST -H "Content-Type: application/json" -d '{"name":"John Doe","email":"john@example.com"}' http://127.0.0.1:5000/api/students
```

## Database

The application uses SQLite by default, which will create a `students.db` file in the project directory. For production, consider using a more robust database like PostgreSQL or MySQL.

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

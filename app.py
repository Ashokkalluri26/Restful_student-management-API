from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_marshmallow import Marshmallow
from marshmallow import fields, validate, ValidationError
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from datetime import datetime
import os
from email_validator import validate_email, EmailNotValidError

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_SORT_KEYS'] = False  # Keep the order of dictionary keys

# Rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# Initialize extensions
db = SQLAlchemy(app)
ma = Marshmallow(app)
migrate = Migrate(app, db)

# Helper Functions
def validate_email_address(email):
    try:
        # Validate email format
        valid = validate_email(email)
        return valid.email
    except EmailNotValidError as e:
        raise ValidationError(str(e))

# Models
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Schemas
class StudentSchema(ma.Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    email = fields.Str(required=True, validate=validate.And(
        validate.Email(error='Not a valid email address'),
        validate_email_address
    ))
    phone = fields.Str(validate=validate.Regexp(
        r'^[0-9\-\+\(\)\s]{10,20}$',
        error='Phone number must be between 10-20 digits and can contain +, -, (, ) and spaces'
    ))
    address = fields.Str(validate=validate.Length(max=200))
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

# Initialize schemas
student_schema = StudentSchema()
students_schema = StudentSchema(many=True)

# Create database tables
with app.app_context():
    db.create_all()

# Helper Functions
def make_error_response(message, status_code=400, **kwargs):
    response = {
        'status': 'error',
        'message': message,
        **kwargs
    }
    return jsonify(response), status_code

def make_success_response(data=None, message=None, status_code=200, **kwargs):
    response = {
        'status': 'success',
        'data': data,
        **kwargs
    }
    if message:
        response['message'] = message
    return jsonify(response), status_code

# Routes
@app.route('/')
def index():
    return make_success_response(
        message='Welcome to Student Management API',
        endpoints={
            'GET /api/students': 'Get all students (supports search, filter, pagination)',
            'GET /api/students/<id>': 'Get a specific student',
            'POST /api/students': 'Create a new student',
            'PUT /api/students/<id>': 'Update a student',
            'DELETE /api/students/<id>': 'Delete a student'
        }
    )

@app.route('/api/students', methods=['GET'])
@limiter.limit("100 per hour")
def get_students():
    # Pagination
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    
    # Filtering
    query = Student.query
    
    # Search by name or email
    search = request.args.get('search')
    if search:
        search = f"%{search}%"
        query = query.filter(
            (Student.name.ilike(search)) | 
            (Student.email.ilike(search)) |
            (Student.phone.ilike(search)) |
            (Student.address.ilike(search))
        )
    
    # Ordering
    sort_by = request.args.get('sort_by', 'name')
    sort_order = request.args.get('sort_order', 'asc')
    
    if hasattr(Student, sort_by):
        column = getattr(Student, sort_by)
        if sort_order.lower() == 'desc':
            column = column.desc()
        query = query.order_by(column)
    
    # Execute query with pagination
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    students = pagination.items
    
    return make_success_response(
        data=students_schema.dump(students),
        pagination={
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }
    )

@app.route('/api/students/<int:student_id>', methods=['GET'])
@limiter.limit("200 per hour")
def get_student(student_id):
    student = Student.query.get_or_404(student_id)
    return make_success_response(data=student_schema.dump(student))

@app.route('/api/students', methods=['POST'])
@limiter.limit("50 per hour")
def create_student():
    try:
        data = request.get_json()
        # Validate the incoming data
        result = student_schema.load(data)
        
        # Check for duplicate email
        if Student.query.filter_by(email=data.get('email')).first():
            return make_error_response('Email already exists', 409)
        
        # Create new student
        student = Student(
            name=data.get('name'),
            email=data.get('email'),
            phone=data.get('phone'),
            address=data.get('address')
        )
        
        db.session.add(student)
        db.session.commit()
        
        return make_success_response(
            data=student_schema.dump(student),
            message='Student created successfully',
            status_code=201
        )
    except ValidationError as err:
        return make_error_response('Validation error', 400, errors=err.messages)

@app.route('/api/students/<int:student_id>', methods=['PUT'])
@limiter.limit("100 per hour")
def update_student(student_id):
    try:
        student = Student.query.get_or_404(student_id)
        data = request.get_json()
        
        # Validate the incoming data
        result = student_schema.load(data, partial=True)
        
        # Check for duplicate email
        if 'email' in data and data['email'] != student.email:
            if Student.query.filter_by(email=data['email']).first():
                return make_error_response('Email already exists', 409)
        
        # Update fields
        if 'name' in data:
            student.name = data['name']
        if 'email' in data:
            student.email = data['email']
        if 'phone' in data:
            student.phone = data['phone']
        if 'address' in data:
            student.address = data['address']
        
        db.session.commit()
        
        return make_success_response(
            data=student_schema.dump(student),
            message='Student updated successfully'
        )
    except ValidationError as err:
        return make_error_response('Validation error', 400, errors=err.messages)

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
@limiter.limit("50 per hour")
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    return make_success_response(message='Student deleted successfully')

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return make_error_response('Resource not found', 404)

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return make_error_response('Internal server error', 500)

@app.errorhandler(429)
def ratelimit_handler(e):
    return make_error_response(
        f"Rate limit exceeded: {e.description}",
        429
    )

# Handle validation errors
@app.errorhandler(ValidationError)
def handle_validation_error(error):
    return make_error_response('Validation error', 400, errors=error.messages)

# Handle 400 Bad Request
@app.errorhandler(400)
def bad_request(error):
    return make_error_response('Bad request', 400)

# Handle 405 Method Not Allowed
@app.errorhandler(405)
def method_not_allowed(error):
    return make_error_response('Method not allowed', 405)

if __name__ == '__main__':
    app.run(debug=True)

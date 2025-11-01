import requests

# Create a new student
def create_student():
    url = 'http://127.0.0.1:5000/api/students'
    data = {
        'name': 'ashok k',
        'email': 'kalluriashok2627@gmail.com',
        'phone': '7569293407',
        'address': 'vanasthalipuram, Hyderabad'
    }
    response = requests.post(url, json=data)
    print("Create Student Response:")
    print(response.json())

# List all students
def list_students():
    url = 'http://127.0.0.1:5000/api/students'
    response = requests.get(url)
    print("\nList Students Response:")
    print(response.json())

if __name__ == '__main__':
    create_student()
    list_students()
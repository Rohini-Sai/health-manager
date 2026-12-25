
from database import initialize_database
from authentication import register_user, authenticate_user

# Initialize database
initialize_database()

print("\n--- Registration Test ---")

success, message = register_user(
    "Test User",
    "testuser",
    "Test12345"
)

print(message)

print("\n--- Login Test ---")

user = authenticate_user("testuser", "Test12345")

if user:
    print("Login successful!")
    print("Welcome,", user["full_name"])
else:
    print("Login failed!")

"""
Example vulnerable code for testing SentinelAI
WARNING: This code contains intentional security vulnerabilities
DO NOT use in production!
"""

import mysql.connector
import hashlib

# VULNERABILITY: Hardcoded credentials
DB_PASSWORD = "super_secret_password_123"
API_KEY = "sk-1234567890abcdef"

class UserAuth:
    def __init__(self):
        # VULNERABILITY: Hardcoded database credentials
        self.db = mysql.connector.connect(
            host="localhost",
            user="admin",
            password="admin123",
            database="userdb"
        )
    
    def login(self, username, password):
        # VULNERABILITY: SQL Injection
        cursor = self.db.cursor()
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        cursor.execute(query)
        return cursor.fetchone()
    
    def hash_password(self, password):
        # VULNERABILITY: Weak cryptography (MD5)
        return hashlib.md5(password.encode()).hexdigest()
    
    def execute_command(self, cmd):
        # VULNERABILITY: Command injection
        import os
        os.system(cmd)
    
    def load_user_file(self, filename):
        # VULNERABILITY: Path traversal
        with open(f"/var/www/users/{filename}", 'r') as f:
            return f.read()
    
    def process_data(self, data):
        # VULNERABILITY: Use of eval
        result = eval(data)
        return result

# More vulnerabilities
def unsafe_deserialization(data):
    # VULNERABILITY: Unsafe deserialization
    import pickle
    return pickle.loads(data)

def generate_token():
    # VULNERABILITY: Insecure random
    import random
    return ''.join([str(random.randint(0, 9)) for _ in range(10)])

import base64
from cryptography.fernet import Fernet

def generate_key():
    return base64.urlsafe_b64encode(Fernet.generate_key()).decode()

def format_key(key):
    """Ensures the key is properly formatted for Fernet"""
    key = key.ljust(32)[:32]  # Ensure exactly 32 characters
    return base64.urlsafe_b64encode(key.encode())

def encrypt_file(data, key):
    formatted_key = format_key(key)  # Fix the key format
    cipher = Fernet(formatted_key)
    encrypted_data = cipher.encrypt(data)
    return encrypted_data

def decrypt_file(data, key):
    formatted_key = format_key(key)  # Fix the key format
    cipher = Fernet(formatted_key)
    decrypted_data = cipher.decrypt(data)
    return decrypted_data

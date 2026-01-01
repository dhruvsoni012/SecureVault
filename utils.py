 
# utils.py
import random
import string

def generate_password(length=16, strong=True):
    chars = string.ascii_letters + string.digits
    if strong:
        chars += string.punctuation
    return ''.join(random.choice(chars) for _ in range(length))
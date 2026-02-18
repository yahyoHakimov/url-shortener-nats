import string

BASE62_ALPHABET = string.digits + string.ascii_uppercase + string.ascii_lowercase

def encode_base62(num: int) -> str:
    """Convert number to string"""
    if num == 0:
        return BASE62_ALPHABET[0]
    
    result = []

    while num:
        num, remainder = divmod(num, 62)
        result.append(BASE62_ALPHABET[remainder])
    
    return ''.join(reversed(result))
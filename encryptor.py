import os
import io
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA256
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from PIL import Image

MAGIC_HEADER = b"AESIMG"

# Mode mapping
# Mode string -> (Mode ID byte, AES mode constant)
MODE_MAP = {
    "ECB": (0, AES.MODE_ECB),
    "CBC": (1, AES.MODE_CBC),
    "CTR": (2, AES.MODE_CTR),
    "GCM": (3, AES.MODE_GCM)
}

INV_MODE_MAP = {v[0]: (k, v[1]) for k, v in MODE_MAP.items()}

def derive_key(password: str, salt: bytes, key_size: int = 32) -> bytes:
    """
    Derives a cryptographic key from a password and salt using PBKDF2.
    key_size: 16 (128-bit), 24 (192-bit), or 32 (256-bit) bytes.
    Uses HMAC-SHA256 with 100,000 iterations (industry standard).
    """
    if key_size not in (16, 24, 32):
        raise ValueError("Key size must be 16 (128-bit), 24 (192-bit), or 32 (256-bit) bytes.")
    return PBKDF2(password, salt, dkLen=key_size, count=100000, hmac_hash_module=SHA256)

def encrypt_file(file_bytes: bytes, password: str, mode_str: str = "GCM", key_size: int = 32, file_ext: str = "") -> bytes:
    """
    Encrypts arbitrary file bytes using AES in the specified mode.
    Packs metadata (magic header, mode, key size, extension, salt, IV/nonce, GCM tag) with ciphertext.
    """
    if mode_str not in MODE_MAP:
        raise ValueError(f"Unsupported AES mode: {mode_str}")
    
    mode_id, aes_mode = MODE_MAP[mode_str]
    salt = os.urandom(16)
    key = derive_key(password, salt, key_size)
    
    iv_or_nonce = b""
    tag = b""
    ciphertext = b""
    
    if aes_mode == AES.MODE_ECB:
        cipher = AES.new(key, aes_mode)
        padded_data = pad(file_bytes, AES.block_size)
        ciphertext = cipher.encrypt(padded_data)
    elif aes_mode == AES.MODE_CBC:
        iv_or_nonce = os.urandom(16)
        cipher = AES.new(key, aes_mode, iv_or_nonce)
        padded_data = pad(file_bytes, AES.block_size)
        ciphertext = cipher.encrypt(padded_data)
    elif aes_mode == AES.MODE_CTR:
        iv_or_nonce = os.urandom(8)
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        ciphertext = cipher.encrypt(file_bytes)
    elif aes_mode == AES.MODE_GCM:
        iv_or_nonce = os.urandom(12)
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        ciphertext, tag = cipher.encrypt_and_digest(file_bytes)
        
    ext_bytes = file_ext.encode('utf-8')
    ext_len = len(ext_bytes)
    if ext_len > 255:
        raise ValueError("File extension is too long (exceeds 255 characters).")
        
    # Header: MAGIC (6B) | MODE_ID (1B) | KEY_SIZE (1B) | EXT_LEN (1B) | SALT_LEN (1B) | IV_LEN (1B) | TAG_LEN (1B)
    header = (
        MAGIC_HEADER + 
        bytes([mode_id, key_size, ext_len, len(salt), len(iv_or_nonce), len(tag)]) +
        ext_bytes +
        salt +
        iv_or_nonce +
        tag
    )
    return header + ciphertext

def decrypt_file(encrypted_bytes: bytes, password: str) -> tuple[bytes, str]:
    """
    Decrypts packed AES-encrypted bytes.
    Extracts metadata and the original file extension from the header.
    """
    if len(encrypted_bytes) < 12:
        raise ValueError("Invalid encrypted file: file too short.")
    
    # Verify magic header
    if encrypted_bytes[:6] != MAGIC_HEADER:
        raise ValueError("Invalid encrypted file: MAGIC header mismatch.")
    
    # Read metadata lengths
    mode_id = encrypted_bytes[6]
    key_size = encrypted_bytes[7]
    ext_len = encrypted_bytes[8]
    salt_len = encrypted_bytes[9]
    iv_len = encrypted_bytes[10]
    tag_len = encrypted_bytes[11]
    
    # Parse data segments
    idx = 12
    ext_bytes = encrypted_bytes[idx : idx + ext_len]
    idx += ext_len
    salt = encrypted_bytes[idx : idx + salt_len]
    idx += salt_len
    iv_or_nonce = encrypted_bytes[idx : idx + iv_len]
    idx += iv_len
    tag = encrypted_bytes[idx : idx + tag_len]
    idx += tag_len
    ciphertext = encrypted_bytes[idx:]
    
    file_ext = ext_bytes.decode('utf-8', errors='ignore')
    
    if mode_id not in INV_MODE_MAP:
        raise ValueError(f"Unsupported mode ID in file: {mode_id}")
    
    mode_str, aes_mode = INV_MODE_MAP[mode_id]
    key = derive_key(password, salt, key_size)
    
    # Decrypt
    decrypted_bytes = b""
    if aes_mode == AES.MODE_ECB:
        cipher = AES.new(key, aes_mode)
        decrypted_padded = cipher.decrypt(ciphertext)
        decrypted_bytes = unpad(decrypted_padded, AES.block_size)
    elif aes_mode == AES.MODE_CBC:
        cipher = AES.new(key, aes_mode, iv_or_nonce)
        decrypted_padded = cipher.decrypt(ciphertext)
        decrypted_bytes = unpad(decrypted_padded, AES.block_size)
    elif aes_mode == AES.MODE_CTR:
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        decrypted_bytes = cipher.decrypt(ciphertext)
    elif aes_mode == AES.MODE_GCM:
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        decrypted_bytes = cipher.decrypt_and_verify(ciphertext, tag)
    else:
        raise ValueError("Unsupported cipher mode.")
        
    return decrypted_bytes, file_ext

def encrypt_pixels(image_bytes: bytes, password: str, mode_str: str = "GCM", key_size: int = 32) -> tuple[bytes, bytes, str, int, int]:
    """
    Encrypts ONLY the pixel payload of an image.
    Returns:
        1. scrambled_image_png_bytes: A valid PNG containing the scrambled pixel data.
        2. raw_ciphertext_bytes: The exact cipher bytes including header for perfect decryption.
        3. original_mode: Image mode string (e.g., RGB, RGBA).
        4. width: Original image width.
        5. height: Original image height.
    """
    if mode_str not in MODE_MAP:
        raise ValueError(f"Unsupported AES mode: {mode_str}")
        
    mode_id, aes_mode = MODE_MAP[mode_str]
    
    # Load the image
    img = Image.open(io.BytesIO(image_bytes))
    original_mode = img.mode
    width, height = img.size
    
    # Standardize image modes for predictability
    if original_mode not in ("RGB", "RGBA", "L"):
        img = img.convert("RGB")
        original_mode = "RGB"
        
    pixel_data = img.tobytes()
    
    salt = os.urandom(16)
    key = derive_key(password, salt, key_size)
    
    iv_or_nonce = b""
    tag = b""
    ciphertext = b""
    
    if aes_mode == AES.MODE_ECB:
        cipher = AES.new(key, aes_mode)
        padded_pixels = pad(pixel_data, AES.block_size)
        ciphertext = cipher.encrypt(padded_pixels)
    elif aes_mode == AES.MODE_CBC:
        iv_or_nonce = os.urandom(16)
        cipher = AES.new(key, aes_mode, iv_or_nonce)
        padded_pixels = pad(pixel_data, AES.block_size)
        ciphertext = cipher.encrypt(padded_pixels)
    elif aes_mode == AES.MODE_CTR:
        iv_or_nonce = os.urandom(8)
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        ciphertext = cipher.encrypt(pixel_data)
    elif aes_mode == AES.MODE_GCM:
        iv_or_nonce = os.urandom(12)
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        ciphertext, tag = cipher.encrypt_and_digest(pixel_data)
        
    # For scrambled display image, truncate the ciphertext back to original pixel byte length.
    # This leaves the file size unchanged and visually matches dimensions.
    display_ciphertext = ciphertext[:len(pixel_data)]
    
    # Reassemble a visual representation
    scrambled_img = Image.frombytes(original_mode, (width, height), display_ciphertext)
    output_buf = io.BytesIO()
    scrambled_img.save(output_buf, format="PNG")
    scrambled_png_bytes = output_buf.getvalue()
    
    # Build complete raw_ciphertext with metadata headers for visual decryption endpoint
    header = (
        MAGIC_HEADER + 
        bytes([mode_id, key_size, len(salt), len(iv_or_nonce), len(tag)]) +
        salt +
        iv_or_nonce +
        tag
    )
    raw_ciphertext = header + ciphertext
    
    return scrambled_png_bytes, raw_ciphertext, original_mode, width, height

def decrypt_pixels(raw_ciphertext: bytes, password: str, original_mode: str, width: int, height: int) -> bytes:
    """
    Decrypts the pixel data hex and rebuilds the original image.
    """
    if len(raw_ciphertext) < 11 or raw_ciphertext[:6] != MAGIC_HEADER:
        raise ValueError("Invalid encrypted data header.")
        
    mode_id = raw_ciphertext[6]
    key_size = raw_ciphertext[7]
    salt_len = raw_ciphertext[8]
    iv_len = raw_ciphertext[9]
    tag_len = raw_ciphertext[10]
    
    idx = 11
    salt = raw_ciphertext[idx : idx + salt_len]
    idx += salt_len
    iv_or_nonce = raw_ciphertext[idx : idx + iv_len]
    idx += iv_len
    tag = raw_ciphertext[idx : idx + tag_len]
    idx += tag_len
    ciphertext = raw_ciphertext[idx:]
    
    if mode_id not in INV_MODE_MAP:
        raise ValueError(f"Unsupported mode ID in visual ciphertext: {mode_id}")
        
    mode_str, aes_mode = INV_MODE_MAP[mode_id]
    key = derive_key(password, salt, key_size)
    
    # Decrypt
    if aes_mode == AES.MODE_ECB:
        cipher = AES.new(key, aes_mode)
        decrypted_padded = cipher.decrypt(ciphertext)
        decrypted_pixels = unpad(decrypted_padded, AES.block_size)
    elif aes_mode == AES.MODE_CBC:
        cipher = AES.new(key, aes_mode, iv_or_nonce)
        decrypted_padded = cipher.decrypt(ciphertext)
        decrypted_pixels = unpad(decrypted_padded, AES.block_size)
    elif aes_mode == AES.MODE_CTR:
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        decrypted_pixels = cipher.decrypt(ciphertext)
    elif aes_mode == AES.MODE_GCM:
        cipher = AES.new(key, aes_mode, nonce=iv_or_nonce)
        decrypted_pixels = cipher.decrypt_and_verify(ciphertext, tag)
    else:
        raise ValueError("Unsupported cipher mode.")
        
    # Rebuild image from decrypted bytes
    decrypted_img = Image.frombytes(original_mode, (width, height), decrypted_pixels)
    output_buf = io.BytesIO()
    decrypted_img.save(output_buf, format="PNG")
    return output_buf.getvalue()

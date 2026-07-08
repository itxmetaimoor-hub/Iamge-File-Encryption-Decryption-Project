import encryptor

def test_file_crypto():
    data = b"Hello world! This is testing data for our AES cipher engine. Let's make sure it handles multiple blocks correctly."
    password = "SuperSecretPassword123!"
    for mode in ["ECB", "CBC", "CTR", "GCM"]:
        for size in [16, 24, 32]:
            enc = encryptor.encrypt_file(data, password, mode, size, file_ext=".txt")
            dec, ext = encryptor.decrypt_file(enc, password)
            assert dec == data, f"Fail for mode {mode} size {size * 8} data"
            assert ext == ".txt", f"Fail for mode {mode} size {size * 8} extension"
            
    print("All file encryption/decryption tests PASSED!")

if __name__ == "__main__":
    test_file_crypto()

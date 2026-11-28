from src.secra.services.encryptor_service import Encryptor_Service
import json, base64

class Json_Service():
    def __init__(self, path: str, encryptor: Encryptor_Service):
        self.path = path
        self.encryptor = encryptor

    # saves file: 
    # firstly the data transfers into bytes, then we generate the salt, key, and the token.
    # we save our envelope with salt and token. The token represents ciphered data and the salt
    # is a chaotic set of bytes to make our data more secure

    def save_file(self, data: dict, master: str) -> None:
        plaintext = json.dumps(data).encode()

        salt = self.encryptor.generate_salt()
        key = self.encryptor.derive_key(master=master, salt=salt)
        token = self.encryptor.encrypt_data(plaintext=plaintext, key=key)

        envelope = {
            "salt": base64.b64encode(salt).decode(),
            "token": token.decode()
        }

        with open(self.path, "w") as f:
            json.dump(envelope, f)

    #loads file:
    #firstly it reads salt and token from the envelope
    #then the function checks is there any errors in case if anyone edited the file externally
    #next the encryptor derives the key with a master password and salt that we read from the envelope
    #the plaintexts being decrypted with key and token and then it loads to the dictionary

    def load_file(self, master: str) -> dict:
        try:
            with open(self.path, "r") as f:
                envelope = json.load(f)
            salt = base64.b64decode(envelope["salt"])
            token = envelope["token"].encode()
        
        except (json.JSONDecodeError, KeyError, AttributeError, ValueError):
            raise Exception("File structure is broken or was edited.")
        
        key = self.encryptor.derive_key(master=master, salt=salt)
        plaintext = self.encryptor.decrypt_data(token=token, key=key)

        return json.loads(plaintext) 
        
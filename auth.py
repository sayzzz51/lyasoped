from authx import TokenPayload, AuthXConfig, AuthX
from pwdlib import PasswordHash
import os 
from dotenv import load_dotenv
from sqlalchemy import select


load_dotenv()
cfg = AuthXConfig(JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY"), JWT_TOKEN_LOCATION=["headers"])
auth = AuthX(config=cfg)

password_hasher = PasswordHash.recommended()
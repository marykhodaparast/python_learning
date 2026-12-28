from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from datetime import datetime, timedelta, timezone

app = FastAPI()
security = HTTPBearer()

SECRET_KEY = "dev-only-secret-key-at-least-32-bytes-long"
ALGORITHM = "HS256"


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    try:
        # decode
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        # raise HTTPException
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token"
        )
        
    return payload

@app.get("/me")
def read_me(current_user: dict = Depends(get_current_user)):
    return {
        "user_id": current_user["sub"], 
        "username": current_user["username"]
    }


@app.post("/token")
def token_endpoint():
    payload = {
        "sub": "1",
        "username": "Mary",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=15),                                                            
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return {"access_token": token}

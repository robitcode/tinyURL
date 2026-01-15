from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from pydantic import HttpUrl, BaseModel,StrictStr

# --------------------------------- Pydantic Model

class url_input(BaseModel):
    # HttpUrl enforces that url starts with http:// or https://
    url:HttpUrl

# --------------------------------- Database
from db import engine, SessionLocal, url_mapping

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
# --------------------------------- App
import string  # for ascii letters & digits
import secrets # random

def generateKey(length = 6):
    characterSet = string.ascii_letters + string.digits
    
    key = "".join(secrets.choice(characterSet) for _ in range(length)) # Generate random key of length 6
    return key


app = FastAPI()
app.mount("/static",StaticFiles(directory="static"),name="static")

# Debug: Get all paths
@app.get('/all')
def get_all(db:Session = Depends(get_db)):
    all_mappings = db.query(url_mapping).all()
    if all_mappings:
        return {"mappings":all_mappings}
    else:
        raise {"error":"No mappings found."}
# Main Page
@app.get('/')
def home():
    path = "index.html"
    return FileResponse(path)

# Two architectural decisions
# 1. Store URLs and search everytime you visit => Slower reads
# 2. Make a unique URL everytime you generate => Faster reads

# /:url <---- Any shortened url goes here as a dynamic parameter
@app.get('/{url}')
def get_url(url:StrictStr,db:Session = Depends(get_db)):
    url_search = db.query(url_mapping).filter(
        url_mapping.url_code == url
    ).first()

    if(url_search):
        return RedirectResponse(url_search.longUrl,status_code=307)
    else:
        return {"error":"Invalid path."}
    
# /add <--- Adds a new url code for a full length URL
@app.post('/add')
def add_url(input:url_input,db:Session = Depends(get_db)):
    print(input)
    check_url = db.query(url_mapping).filter(
        url_mapping.longUrl == str(input.url)
    ).first()

    if(check_url):
        return {"message":"URL already exists","url":check_url.url_code}
    else:
        url = generateKey()

        # Loop to make sure there are no duplicates generated for keys that already exist in db
        while db.query(url_mapping).filter(url_mapping.url_code == str(input.url)).first():
            url = generateKey()
        
        new_mapping = url_mapping(longUrl = str(input.url),url_code = url) #Create new mapping
        db.add(new_mapping)
        db.commit()
        db.refresh(new_mapping)
        return {"message":"URL successfully generated!","url":new_mapping.url_code}

@app.delete('/delete/{code}')
def delete(code,db:Session = Depends(get_db)):
    mapping_delete = db.query(url_mapping).filter(
        url_mapping.url_code == code
        ).first()
    if(mapping_delete):
        db.delete(mapping_delete)
        db.commit()
        return {"message":"Successfully deleted"}
    else:
        return {"error":"URL mapping not found."}
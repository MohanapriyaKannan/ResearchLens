
from pathlib import Path
import shutil
import re
from datetime import datetime, timezone

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Depends,
    Form
)

from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import create_users_table, create_user

from backend.auth import (
    hash_password,
    authenticate_user,
    create_access_token,
    get_current_user
)

from backend.research_planner import create_research_plan
from backend.retriever import search_documents_balanced
from backend.report_generator import generate_research_report
from backend.verifier import verify_report
from backend.ingestion import process_single_document


app = FastAPI(
    title="ResearchLens API",
    description="Agentic Research and Knowledge Intelligence System",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DOCUMENT_FOLDER = Path("documents")
DOCUMENT_FOLDER.mkdir(exist_ok=True)


@app.on_event("startup")
def startup_event():
    create_users_table()


# Request models

class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class ResearchRequest(BaseModel):
    question: str


# Home endpoint

@app.get("/")
def home():
    return {
        "message": "Welcome to ResearchLens API",
        "status": "running"
    }


# Health check

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "ResearchLens"
    }


# User registration

@app.post("/register")
def register_user(request: RegisterRequest):

    email = request.email.strip().lower()

    if not re.fullmatch(
        r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+",
        email
    ):
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid email address."
        )

    password = request.password

    if not password.strip():
        raise HTTPException(
            status_code=400,
            detail="Password cannot be empty."
        )

    password_hashed = hash_password(password)

    user = create_user(email, password_hashed)

    if user is None:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists."
        )

    token = create_access_token(user["id"])

    return {
        "message": "Account created successfully!",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"]
        }
    }


# JSON login for React

@app.post("/login")
def login_user(request: LoginRequest):

    user = authenticate_user(
        request.email,
        request.password
    )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password."
        )

    token = create_access_token(user["id"])

    return {
        "message": "Login successful!",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"]
        }
    }


# Form login for Swagger

@app.post("/token")
def swagger_login(
    username: str = Form(...),
    password: str = Form(...)
):

    user = authenticate_user(username, password)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password."
        )

    token = create_access_token(user["id"])

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# Protected PDF upload

@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No filename provided."
        )

    if Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    safe_filename = Path(file.filename).name

    user_folder = DOCUMENT_FOLDER / f"user_{current_user['id']}"
    user_folder.mkdir(parents=True, exist_ok=True)

    file_path = user_folder / safe_filename

    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="A document with this filename already exists."
        )

    try:

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = process_single_document(
            file_path,
            user_id=current_user["id"]
        )

        return {
            "status": "success",
            "message": "PDF uploaded and indexed successfully.",
            "uploaded_by": current_user["email"],
            "document": result
        }

    except Exception as error:

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        await file.close()


# Protected personal document library

@app.get("/documents")
def get_user_documents(
    current_user: dict = Depends(get_current_user)
):

    user_folder = DOCUMENT_FOLDER / f"user_{current_user['id']}"

    if not user_folder.exists():
        return {
            "status": "success",
            "total_documents": 0,
            "documents": []
        }

    documents = []

    for file_path in user_folder.iterdir():

        if file_path.is_file() and file_path.suffix.lower() == ".pdf":

            file_info = file_path.stat()

            documents.append({
                "filename": file_path.name,
                "size_bytes": file_info.st_size,
                "uploaded_at": datetime.fromtimestamp(
                    file_info.st_mtime,
                    tz=timezone.utc
                ).isoformat()
            })

    documents.sort(
        key=lambda document: document["uploaded_at"],
        reverse=True
    )

    return {
        "status": "success",
        "total_documents": len(documents),
        "documents": documents
    }


# Protected research endpoint

@app.post("/research")
def conduct_research(
    request: ResearchRequest,
    current_user: dict = Depends(get_current_user)
):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Research question cannot be empty."
        )

    try:

        research_plan = create_research_plan(question)

        all_evidence = {}

        for sub_question in research_plan["sub_questions"]:

            sub_question_text = sub_question["question"]

            evidence = search_documents_balanced(
                sub_question_text,
                per_document=2,
                user_id=current_user["id"]
            )

            all_evidence[sub_question_text] = evidence

        report = generate_research_report(
            question,
            research_plan,
            all_evidence
        )

        verification = verify_report(
            report,
            all_evidence
        )

        return {
            "status": "success",
            "question": question,
            "research_plan": research_plan,
            "evidence": all_evidence,
            "report": report,
            "verification": verification
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

"""
Quick Notes API - Supabase Auth + CRUD Demo
A simple authenticated note-taking API using FastAPI and Supabase
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from supabase import create_client, Client
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Quick Notes API",
    description="A simple authenticated note-taking API with Supabase",
    version="1.0.0"
)

# Initialize Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in .env file")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Security
security = HTTPBearer()

# ==================== MODELS ====================

class UserSignup(BaseModel):
    """Model for user signup"""
    email: str = Field(..., example="user@example.com")
    password: str = Field(..., min_length=6, example="secure_password123")

class UserLogin(BaseModel):
    """Model for user login"""
    email: str = Field(..., example="user@example.com")
    password: str = Field(..., example="secure_password123")

class NoteCreate(BaseModel):
    """Model for creating a note"""
    title: str = Field(..., min_length=1, max_length=200, example="My First Note")
    content: Optional[str] = Field(None, example="This is the content of my note.")

class NoteUpdate(BaseModel):
    """Model for updating a note (all fields optional)"""
    title: Optional[str] = Field(None, min_length=1, max_length=200, example="Updated Title")
    content: Optional[str] = Field(None, example="Updated content")

class Note(BaseModel):
    """Complete note model"""
    id: str
    user_id: str
    title: str
    content: Optional[str]
    created_at: datetime
    updated_at: datetime

class AuthResponse(BaseModel):
    """Response model for authentication"""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str

class SignupResponse(BaseModel):
    """Response model for signup - handles both confirmed and unconfirmed cases"""
    message: str
    email_confirmation_required: bool = False
    user_id: str
    email: str
    access_token: Optional[str] = None
    token_type: Optional[str] = None

# ==================== HELPER FUNCTIONS ====================

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Verify JWT token and return user info
    """
    try:
        token = credentials.credentials
        # Verify token with Supabase
        user = supabase.auth.get_user(token)
        
        if not user or not user.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return {
            "id": user.user.id,
            "email": user.user.email
        }
    except Exception as e:
        error_msg = "Could not validate credentials: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_msg,
            headers={"WWW-Authenticate": "Bearer"},
        )

# ==================== ROUTES ====================

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Quick Notes API - Supabase Auth + CRUD Demo",
        "version": "1.0.0",
        "endpoints": {
            "auth": {
                "signup": "POST /auth/signup",
                "login": "POST /auth/login"
            },
            "notes": {
                "create": "POST /notes",
                "list": "GET /notes",
                "get": "GET /notes/{note_id}",
                "update": "PUT /notes/{note_id}",
                "delete": "DELETE /notes/{note_id}"
            },
            "docs": "/docs"
        }
    }

# ==================== AUTH ENDPOINTS ====================

@app.post("/auth/signup", response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
async def signup(user: UserSignup):
    """
    Create a new user account
    
    Returns different responses based on email confirmation settings:
    - If confirmation required: Returns message asking user to check email
    - If confirmation disabled: Returns access token immediately
    
    This demonstrates proper handling of production authentication flows.
    """
    try:
        # Sign up user with Supabase Auth
        response = supabase.auth.sign_up({
            "email": user.email,
            "password": user.password
        })
        
        if not response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not create user. Email may already be registered."
            )
        
        # Check if email confirmation is required
        if not response.session or not response.session.access_token:
            # Email confirmation required - production-ready secure flow
            return SignupResponse(
                message="User created successfully. Please check your email to confirm your account before logging in.",
                email_confirmation_required=True,
                user_id=response.user.id,
                email=response.user.email
            )
        
        # Email confirmation disabled - return tokens immediately (for development/testing)
        return SignupResponse(
            message="User created and logged in successfully",
            email_confirmation_required=False,
            user_id=response.user.id,
            email=response.user.email,
            access_token=response.session.access_token,
            token_type="bearer"
        )
    
    except Exception as e:
        error_msg = "Signup failed: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

@app.post("/auth/login", response_model=AuthResponse)
async def login(user: UserLogin):
    """
    Login with email and password
    
    Note: If email confirmation is enabled, users must confirm their email
    before they can log in.
    """
    try:
        # Sign in with Supabase Auth
        response = supabase.auth.sign_in_with_password({
            "email": user.email,
            "password": user.password
        })
        
        if not response.user or not response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        return AuthResponse(
            access_token=response.session.access_token,
            user_id=response.user.id,
            email=response.user.email
        )
    
    except Exception as e:
        error_msg = "Login failed: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_msg
        )

# ==================== NOTES ENDPOINTS ====================

@app.post("/notes", response_model=Note, status_code=status.HTTP_201_CREATED)
async def create_note(
    note: NoteCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new note (requires authentication)
    """
    try:
        user_id = current_user["id"]
        # Insert note into database
        response = supabase.table("notes").insert({
            "user_id": user_id,
            "title": note.title,
            "content": note.content
        }).execute()
        
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not create note"
            )
        
        return response.data[0]
    
    except Exception as e:
        error_msg = "Failed to create note: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

@app.get("/notes", response_model=List[Note])
async def get_notes(current_user: dict = Depends(get_current_user)):
    """
    Get all notes for the authenticated user
    """
    try:
        user_id = current_user["id"]
        # Query notes for current user (RLS handles filtering)
        response = supabase.table("notes").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        
        return response.data
    
    except Exception as e:
        error_msg = "Failed to fetch notes: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )

@app.get("/notes/{note_id}", response_model=Note)
async def get_note(
    note_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get a specific note by ID (must belong to authenticated user)
    """
    try:
        user_id = current_user["id"]
        # Query specific note (RLS ensures user owns it)
        response = supabase.table("notes").select("*").eq("id", note_id).eq("user_id", user_id).execute()
        
        if not response.data:
            error_msg = "Note with ID " + note_id + " not found"
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_msg
            )
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        error_msg = "Failed to fetch note: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )

@app.put("/notes/{note_id}", response_model=Note)
async def update_note(
    note_id: str,
    note_update: NoteUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Update a note (must belong to authenticated user)
    """
    try:
        user_id = current_user["id"]
        # Build update data (only include provided fields)
        update_data = {}
        if note_update.title is not None:
            update_data["title"] = note_update.title
        if note_update.content is not None:
            update_data["content"] = note_update.content
        
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )
        
        # Add updated timestamp
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        # Update note (RLS ensures user owns it)
        response = supabase.table("notes").update(update_data).eq("id", note_id).eq("user_id", user_id).execute()
        
        if not response.data:
            error_msg = "Note with ID " + note_id + " not found"
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_msg
            )
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        error_msg = "Failed to update note: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

@app.delete("/notes/{note_id}")
async def delete_note(
    note_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Delete a note (must belong to authenticated user)
    """
    try:
        user_id = current_user["id"]
        # Delete note (RLS ensures user owns it)
        response = supabase.table("notes").delete().eq("id", note_id).eq("user_id", user_id).execute()
        
        if not response.data:
            error_msg = "Note with ID " + note_id + " not found"
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_msg
            )
        
        return {
            "message": "Note " + note_id + " deleted successfully",
            "deleted_note_id": note_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        error_msg = "Failed to delete note: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "supabase_connected": bool(supabase)
    }
# 🔐 Quick Notes API - Supabase Auth + CRUD Demo

A production-ready REST API demonstrating authentication, database integration, and Row Level Security (RLS) using FastAPI and Supabase. This project showcases modern full-stack development practices with proper user authentication and secure data management.

## 📸 Screenshots

### API Documentation (Swagger UI)
![Swagger UI](./screenshots/auth-signup-api-screenshot1.png)

### User Authentication - Signup
**Request:**
![Signup Request](./screenshots/auth-signup-screenshot1.png)

**Response:**
![Signup Response](./screenshots/auth-signup-screenshot2.png)

### Create Note
**Request:**
![Create Note Request](./screenshots/create-note-screenshot1.png)

**Response:**
![Create Note Response](./screenshots/create-note-screenshot2.png)

### Get Notes
**Request:**
![Get Notes Request](./screenshots/get-notes-screenshot1.png)

**Response:**
![Get Notes Response](./screenshots/get-notes-screenshot2.png)

## ✨ Features

### Authentication
- 🔐 **User Signup** - Create new accounts with email/password
- 🔑 **User Login** - JWT-based authentication
- 📧 **Email Confirmation Support** - Handles both confirmed and unconfirmed flows
- 🛡️ **Production-Ready Auth** - Demonstrates proper handling of auth edge cases

### Notes Management (CRUD)
- ✅ **Create Notes** - Add new notes with title and content
- 📖 **Read Notes** - Get all notes or specific note by ID
- ✏️ **Update Notes** - Modify existing notes (partial updates supported)
- 🗑️ **Delete Notes** - Remove notes permanently
- 🔒 **User-Specific Data** - Notes are private to each user (RLS)

### Security
- 🔐 **JWT Authentication** - Bearer token authentication on all note endpoints
- 🛡️ **Row Level Security (RLS)** - Database-level security policies
- 🚫 **Authorization** - Users can only access their own notes
- ✅ **Data Validation** - Pydantic models ensure data integrity

### Developer Experience
- 📚 **Auto-Generated Docs** - Interactive Swagger/OpenAPI documentation
- 🧪 **Easy Testing** - Try all endpoints directly in the browser
- 🔍 **Type Safety** - Full type hints throughout codebase
- 📝 **Clear Error Messages** - Helpful error responses

## 🛠️ Tech Stack

### Core Technologies
- **FastAPI 0.115.5** - Modern async web framework
- **Python 3.11+** - Latest Python features
- **Supabase** - Backend-as-a-Service (Auth + Database)
- **PostgreSQL** - Supabase managed database with RLS

### Key Libraries
- **Pydantic 2.10.3** - Data validation and serialization
- **Uvicorn 0.32.1** - ASGI server
- **python-dotenv 1.0.1** - Environment variable management
- **supabase-py 2.10.0** - Official Supabase Python client

## 📂 Project Structure

```
QuickNotesAPI/
├── main.py              # Main FastAPI application
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (not in git)
├── .gitignore          # Git ignore file
├── README.md           # This file
└── screenshots/        # Portfolio screenshots
    ├── auth-signup-api-screenshot1.png
    ├── auth-signup-screenshot1.png
    ├── auth-signup-screenshot2.png
    ├── create-note-screenshot1.png
    ├── create-note-screenshot2.png
    ├── get-notes-screenshot1.png
    └── get-notes-screenshot2.png
```

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or higher
- A Supabase account (free tier works!)
- pip or pipenv

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd QuickNotesAPI
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up Supabase**
   - Go to [supabase.com](https://supabase.com) and create a new project
   - Go to **SQL Editor** and run the database setup script (see below)
   - Get your **Project URL** and **anon key** from Project Settings → API

5. **Configure environment variables**
   
   Create a `.env` file in the project root:
```env
SUPABASE_URL=your_project_url_here
SUPABASE_KEY=your_anon_key_here
```

6. **Run the database setup**
   
   In your Supabase SQL Editor, run:
```sql
-- Create notes table
CREATE TABLE notes (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE NOT NULL,
  title TEXT NOT NULL,
  content TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Enable Row Level Security
ALTER TABLE notes ENABLE ROW LEVEL SECURITY;

-- Policy: Users can only see their own notes
CREATE POLICY "Users can view their own notes"
  ON notes FOR SELECT
  USING (auth.uid() = user_id);

-- Policy: Users can insert their own notes
CREATE POLICY "Users can insert their own notes"
  ON notes FOR INSERT
  WITH CHECK (auth.uid() = user_id);

-- Policy: Users can update their own notes
CREATE POLICY "Users can update their own notes"
  ON notes FOR UPDATE
  USING (auth.uid() = user_id);

-- Policy: Users can delete their own notes
CREATE POLICY "Users can delete their own notes"
  ON notes FOR DELETE
  USING (auth.uid() = user_id);
```

7. **Start the development server**
```bash
uvicorn main:app --reload
```

8. **Open the interactive docs**
   
   Visit: http://127.0.0.1:8000/docs

## 📖 API Documentation

### Base URL
```
http://127.0.0.1:8000
```

### Authentication Endpoints

#### Sign Up
```http
POST /auth/signup
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure_password123"
}
```

**Response (Email Confirmation Disabled):**
```json
{
  "message": "User created and logged in successfully",
  "email_confirmation_required": false,
  "user_id": "uuid-here",
  "email": "user@example.com",
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

**Response (Email Confirmation Enabled):**
```json
{
  "message": "User created successfully. Please check your email to confirm your account before logging in.",
  "email_confirmation_required": true,
  "user_id": "uuid-here",
  "email": "user@example.com"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure_password123"
}
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user_id": "uuid-here",
  "email": "user@example.com"
}
```

### Notes Endpoints (Require Authentication)

All notes endpoints require the `Authorization` header:
```
Authorization: Bearer <your_access_token>
```

#### Create Note
```http
POST /notes
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "My Note Title",
  "content": "Note content here"
}
```

#### Get All Notes
```http
GET /notes
Authorization: Bearer <token>
```

#### Get Single Note
```http
GET /notes/{note_id}
Authorization: Bearer <token>
```

#### Update Note
```http
PUT /notes/{note_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Updated Title",
  "content": "Updated content"
}
```

#### Delete Note
```http
DELETE /notes/{note_id}
Authorization: Bearer <token>
```

## 🎯 Skills Demonstrated

### Backend Development
- ✅ REST API design and implementation
- ✅ HTTP methods (GET, POST, PUT, DELETE)
- ✅ Proper status codes (200, 201, 400, 401, 404, 500)
- ✅ Request/response modeling with Pydantic
- ✅ Error handling and validation

### Authentication & Security
- ✅ JWT-based authentication
- ✅ Password hashing (handled by Supabase)
- ✅ Bearer token authorization
- ✅ Production-ready auth flows
- ✅ Email confirmation handling

### Database Integration
- ✅ Supabase/PostgreSQL integration
- ✅ CRUD operations
- ✅ Row Level Security (RLS)
- ✅ Foreign key relationships
- ✅ Timestamp tracking

### Python Best Practices
- ✅ Type hints throughout
- ✅ Pydantic models for validation
- ✅ Environment variable management
- ✅ Clean code structure
- ✅ Comprehensive docstrings
- ✅ Proper error handling

## 🧪 Testing the API

### Using Swagger UI (Recommended)

1. Start the server: `uvicorn main:app --reload`
2. Open http://127.0.0.1:8000/docs
3. Sign up a new user via POST /auth/signup
4. Copy the `access_token` from the response
5. Click the "Authorize" button (🔒 at top right)
6. Paste your token and click "Authorize"
7. Now you can test all the notes endpoints!

### Using curl

**Sign Up:**
```bash
curl -X POST http://127.0.0.1:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

**Create Note:**
```bash
curl -X POST http://127.0.0.1:8000/notes \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{"title":"My Note","content":"Note content"}'
```

**Get All Notes:**
```bash
curl -X GET http://127.0.0.1:8000/notes \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 🔒 Security Features

### Row Level Security (RLS)
This API uses Supabase's Row Level Security to ensure users can only access their own data. Even if someone gets a valid JWT token, they can only:
- See their own notes
- Create notes under their own user_id
- Update/delete only their own notes

The database enforces these rules at the PostgreSQL level, making it impossible to bypass via API manipulation.

### JWT Authentication
- Tokens are issued by Supabase Auth
- Tokens are verified on every protected endpoint
- Invalid/expired tokens return 401 Unauthorized
- Tokens include user identity (user_id, email)

## 🎨 Code Quality

- **Type Safety**: Full type hints for IDE support and type checking
- **Documentation**: Comprehensive docstrings on all functions
- **Error Handling**: Graceful error responses with helpful messages
- **Validation**: Pydantic models validate all inputs
- **Clean Code**: Modular structure, clear naming conventions
- **Production-Ready**: Environment variables, proper secret management

## 📝 Environment Variables

Required environment variables in `.env`:
```env
# Supabase Configuration
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJxxx...
```

**Never commit your `.env` file to git!**

## 🚀 Deployment

This API can be deployed to:
- **Railway** - Easy deployment with automatic HTTPS
- **Render** - Free tier available
- **Heroku** - Classic PaaS
- **AWS Lambda** - Serverless deployment
- **DigitalOcean App Platform** - Simple and affordable

Make sure to set your environment variables in your deployment platform!

## 🔄 Future Enhancements

Potential features for v2.0:
- [ ] Password reset functionality
- [ ] Email verification flow
- [ ] Note sharing between users
- [ ] Note categories/tags
- [ ] Full-text search
- [ ] Rate limiting
- [ ] API key authentication
- [ ] Pagination for notes
- [ ] Sorting and filtering options
- [ ] Note attachments/files

## 💼 Portfolio Value

This project demonstrates:
- **Full-Stack Skills**: Authentication + Database + API
- **Security Awareness**: RLS, JWT, proper auth flows
- **Modern Tools**: FastAPI, Supabase, Python 3.11+
- **Production Practices**: Environment vars, error handling, documentation
- **Clean Code**: Type safety, validation, structure

Perfect for showcasing to potential clients who need:
- Authentication systems
- REST API development
- Database integration
- Supabase/Firebase alternatives
- Python backend work

## 👨‍💻 Developer

Built by **Raymond** as part of a freelance developer portfolio.

**Skills Demonstrated:**
- FastAPI & Python Backend Development
- Supabase & PostgreSQL
- JWT Authentication
- REST API Design
- Row Level Security
- API Documentation
- Modern Python Practices

## 📄 License

This is a portfolio/demonstration project. Feel free to use it as inspiration for your own projects!

---

**Made with 💪 by Raymond | Full-Stack Developer | December 2025**
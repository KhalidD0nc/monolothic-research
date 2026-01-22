# Monolithic Research Project - Task Board Application

A full-stack Kanban-style task management application built with a **monolithic architecture** for educational and research purposes. This project demonstrates intentional monolithic design patterns with all business logic inline within API endpoints.

## 🎯 Project Overview

This is a Trello-like task board application featuring:
- **User authentication** with JWT tokens
- **Board management** with owner/member roles
- **Drag-and-drop task organization** across lists
- **Team collaboration** with member management
- **Real-time updates** via Redux state management

### Research Focus

This project serves as a **comparative study of monolithic vs microservices architecture**. The backend deliberately uses a monolithic approach where:
- All business logic is self-contained within each API endpoint
- No service layer abstraction
- No shared helper functions for permissions
- Intentional code duplication for readability and research purposes

## ✨ Key Features

### User Management
- ✅ User registration and authentication
- ✅ JWT-based session management
- ✅ Secure password hashing with Django's built-in utilities

### Board Management
- ✅ Create, update, and delete boards
- ✅ Board ownership and member management
- ✅ Role-based access control (admin/member)
- ✅ Multi-user collaboration

### Task Organization
- ✅ Create lists within boards
- ✅ Create, update, and delete tasks
- ✅ Drag-and-drop task reordering
- ✅ Move tasks between lists
- ✅ Task assignment to users
- ✅ Due date tracking
- ✅ Position-based ordering

### User Interface
- ✅ Modern, responsive design with Tailwind CSS
- ✅ Intuitive drag-and-drop interface
- ✅ Real-time state updates with Redux
- ✅ Protected routes and authentication guards

## 🛠️ Technology Stack

### Backend
- **Framework**: Django 4.2+ with Python
- **API**: Django Ninja (FastAPI-style for Django)
- **Authentication**: JWT tokens with python-jose
- **Database**: SQLite (default, easily configurable)
- **CORS**: django-cors-headers for cross-origin requests

### Frontend
- **Framework**: React 18 with TypeScript
- **State Management**: Redux Toolkit
- **Routing**: React Router DOM v6
- **Drag & Drop**: @hello-pangea/dnd (maintained fork of react-beautiful-dnd)
- **HTTP Client**: Axios
- **Styling**: Tailwind CSS
- **Build Tool**: Create React App

## 📁 Project Structure

```
monolothic-research/
├── backend/                 # Django backend application
│   ├── app/                # Main Django app
│   │   ├── models.py       # Database models (User, Board, List, Task)
│   │   ├── api.py          # Monolithic API endpoints
│   │   ├── schemas.py      # Pydantic-style schemas for validation
│   │   ├── auth.py         # JWT authentication logic
│   │   ├── settings.py     # Django configuration
│   │   └── urls.py         # URL routing
│   ├── manage.py           # Django management script
│   └── requirements.txt    # Python dependencies
│
├── frontend/               # React frontend application
│   ├── src/
│   │   ├── components/     # Reusable React components
│   │   ├── pages/          # Page-level components
│   │   ├── api.ts          # API client functions
│   │   ├── store.ts        # Redux store configuration
│   │   ├── types.ts        # TypeScript type definitions
│   │   └── App.tsx         # Main application component
│   ├── package.json        # Node.js dependencies
│   └── tailwind.config.js  # Tailwind CSS configuration
│
└── README.md               # This file
```

## 🚀 Getting Started

### Prerequisites

- **Python 3.8+** installed
- **Node.js 16+** and npm installed
- Git for version control

### Backend Setup

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser** (optional):
   ```bash
   python manage.py createsuperuser
   ```

6. **Start the development server**:
   ```bash
   python manage.py runserver
   ```

   The backend API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm start
   ```

   The frontend will be available at `http://localhost:3000`

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login and receive JWT token
- `GET /api/auth/me` - Get current user info (requires auth)

### Boards
- `GET /api/boards/` - List all boards where user is a member
- `POST /api/boards/` - Create a new board
- `GET /api/boards/{id}` - Get board details with lists and tasks
- `PUT /api/boards/{id}` - Update board title (admin only)
- `DELETE /api/boards/{id}` - Delete board (owner only)
- `POST /api/boards/{id}/members` - Add member to board (admin only)
- `DELETE /api/boards/{id}/members/{user_id}` - Remove member (admin only)

### Lists
- `POST /api/boards/{board_id}/lists` - Create a new list
- `PUT /api/boards/lists/{id}` - Update list title
- `DELETE /api/boards/lists/{id}` - Delete list and all tasks

### Tasks
- `POST /api/lists/{list_id}/tasks` - Create a new task
- `GET /api/tasks/{id}` - Get task details
- `PUT /api/tasks/{id}` - Update task properties
- `DELETE /api/tasks/{id}` - Delete task
- `PUT /api/tasks/{id}/move` - Move task to different list/position

### Authentication Header
All protected endpoints require a JWT token:
```
Authorization: Bearer <your-jwt-token>
```

## 🏗️ Architecture Highlights

### Monolithic Backend Design

This project intentionally uses a **monolithic architecture** as part of a research initiative:

1. **Self-Contained Endpoints**: Each API endpoint contains all business logic inline
2. **No Service Layer**: No abstraction of business logic into separate service classes
3. **Inline Validation**: All validation logic is duplicated within each endpoint
4. **Inline Permissions**: Permission checks are repeated in each endpoint
5. **Code Duplication**: Intentional duplication for educational comparison

**Example from `api.py`**:
```python
@router.post("/boards/", response=BoardOut, auth=auth, tags=['Boards'])
def create_board(request, data: BoardIn):
    """MONOLITHIC: Create board - all logic inline"""
    
    # ====== GET USER (inline) ======
    user = request.auth
    
    # ====== VALIDATION (inline) ======
    if not data.title or not data.title.strip():
        raise HttpError(400, "Title is required")
    
    # ====== CREATE BOARD (inline) ======
    board = Board.objects.create(title=data.title, owner=user)
    
    # ====== ADD USER AS ADMIN MEMBER (inline) ======
    BoardMember.objects.create(board=board, user=user, role='admin')
    
    # ====== FORMAT RESPONSE (inline) ======
    return {...}
```

### Frontend Architecture

- **Component-Based**: Modular React components for reusability
- **State Management**: Redux for global state (auth, boards, tasks)
- **Type Safety**: TypeScript for compile-time type checking
- **Responsive Design**: Mobile-first approach with Tailwind CSS

## 🎨 Database Schema

### Core Models

**User**
- `id`: Primary key
- `email`: Unique email address
- `password_hash`: Hashed password
- `name`: User's display name
- `created_at`: Timestamp

**Board**
- `id`: Primary key
- `title`: Board name
- `owner`: Foreign key to User
- `created_at`: Timestamp

**BoardMember**
- `id`: Primary key
- `board`: Foreign key to Board
- `user`: Foreign key to User
- `role`: 'admin' or 'member'

**List**
- `id`: Primary key
- `title`: List name
- `board`: Foreign key to Board
- `position`: Integer for ordering
- `created_at`: Timestamp

**Task**
- `id`: Primary key
- `title`: Task title
- `description`: Task description (optional)
- `list`: Foreign key to List
- `position`: Integer for ordering
- `assignee`: Foreign key to User (optional)
- `due_date`: Date (optional)
- `created_at`: Timestamp

## 📝 Development Guidelines

### Backend Development

1. **Maintain Monolithic Pattern**: Keep all logic inline within endpoints
2. **Avoid Abstractions**: Don't create service layers or helper functions
3. **Document Intentional Duplication**: Use comments to explain monolithic approach
4. **Follow Django Conventions**: Use Django's built-in features

### Frontend Development

1. **Use TypeScript**: Maintain type safety throughout
2. **Component Modularity**: Keep components focused and reusable
3. **Redux Best Practices**: Use Redux Toolkit for state management
4. **Responsive Design**: Ensure mobile compatibility

### Code Style

**Backend**:
- Follow PEP 8 style guide
- Use type hints where beneficial
- Keep inline comments explaining monolithic approach

**Frontend**:
- Follow React and TypeScript best practices
- Use functional components with hooks
- Maintain consistent naming conventions

## 🧪 Testing

### Backend Testing
```bash
cd backend
python manage.py test
```

### Frontend Testing
```bash
cd frontend
npm test
```

## 🚢 Deployment

### Backend Deployment

1. **Set environment variables**:
   - `SECRET_KEY`: Django secret key
   - `DEBUG`: Set to `False` in production
   - `ALLOWED_HOSTS`: Add your domain

2. **Configure production database**:
   - Update `DATABASES` in `settings.py`
   - Consider PostgreSQL for production

3. **Collect static files**:
   ```bash
   python manage.py collectstatic
   ```

4. **Use a production server** (e.g., Gunicorn):
   ```bash
   gunicorn app.wsgi:application
   ```

### Frontend Deployment

1. **Build the production bundle**:
   ```bash
   npm run build
   ```

2. **Deploy the `build/` directory** to your hosting service (Netlify, Vercel, S3, etc.)

3. **Configure environment variables**:
   - `REACT_APP_API_URL`: Backend API URL

## 🔐 Security Considerations

- **JWT Secret**: Change the Django `SECRET_KEY` in production
- **CORS Configuration**: Restrict `ALLOWED_HOSTS` and CORS origins in production
- **HTTPS**: Always use HTTPS in production
- **Password Policies**: Consider implementing stronger password requirements
- **Rate Limiting**: Add rate limiting for API endpoints
- **Input Validation**: All inputs are validated on the backend

## 📚 Learning Resources

This project demonstrates:
- Monolithic architecture patterns
- Django Ninja for building APIs
- React with TypeScript
- Redux Toolkit for state management
- JWT authentication
- Drag-and-drop interfaces
- RESTful API design

## 🤝 Contributing

This is a research project, but contributions are welcome:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

**Note**: Maintain the monolithic architecture pattern when contributing to backend code.

## 📄 License

This project is available for educational and research purposes.

## 🙏 Acknowledgments

- Django and Django Ninja communities
- React and Redux communities
- All contributors to the open-source libraries used

## 📧 Contact

For questions or feedback about this research project, please open an issue in the repository.

---

**Built with ❤️ for learning and research purposes**

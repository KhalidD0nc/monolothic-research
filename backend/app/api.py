"""
MONOLITHIC API - All logic inline in each endpoint.
NO service layer, NO permission helpers, NO reusable functions.
Each endpoint is SELF-CONTAINED and readable top-to-bottom.
Code duplication is INTENTIONAL.
"""

from ninja import Router
from ninja.errors import HttpError
from django.db.models import Max, F
from datetime import datetime
from typing import List as ListType

from .models import User, Board, BoardMember, List, Task
from .schemas import (
    RegisterIn, LoginIn, UserOut, AuthResponse,
    BoardIn, BoardOut, BoardDetailOut, AddMemberIn, MemberOut,
    ListIn, ListOut,
    TaskIn, TaskUpdateIn, TaskMoveIn, TaskOut
)
from .auth import AuthBearer, create_token

router = Router()
auth = AuthBearer()

ALLOWED_TASK_PRIORITIES = ['low', 'medium', 'high']


# ============================================================================
# AUTH ENDPOINTS
# ============================================================================

@router.post("/auth/register", response=AuthResponse, tags=['Auth'])
def register(request, data: RegisterIn):
    """MONOLITHIC: All registration logic inline"""

    # ====== VALIDATION (inline) ======
    if not data.email or not data.email.strip():
        raise HttpError(400, "Email is required")
    if not data.password or len(data.password) < 1:
        raise HttpError(400, "Password is required")
    if not data.name or not data.name.strip():
        raise HttpError(400, "Name is required")

    # ====== CHECK EXISTING USER (inline) ======
    existing_user = User.objects.filter(email=data.email).first()
    if existing_user:
        raise HttpError(400, "Email already registered")

    # ====== CREATE USER (inline) ======
    user = User(
        email=data.email,
        name=data.name
    )
    user.set_password(data.password)
    user.save()

    # ====== CREATE TOKEN (inline) ======
    token = create_token(user.id)

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "user": {"id": user.id, "email": user.email, "name": user.name},
        "token": token
    }


@router.post("/auth/login", response=AuthResponse, tags=['Auth'])
def login(request, data: LoginIn):
    """MONOLITHIC: All login logic inline"""

    # ====== VALIDATION (inline) ======
    if not data.email or not data.email.strip():
        raise HttpError(400, "Email is required")
    if not data.password:
        raise HttpError(400, "Password is required")

    # ====== FIND USER (inline) ======
    try:
        user = User.objects.get(email=data.email)
    except User.DoesNotExist:
        raise HttpError(401, "Invalid credentials")

    # ====== CHECK PASSWORD (inline) ======
    if not user.check_password(data.password):
        raise HttpError(401, "Invalid credentials")

    # ====== CREATE TOKEN (inline) ======
    token = create_token(user.id)

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "user": {"id": user.id, "email": user.email, "name": user.name},
        "token": token
    }


@router.get("/auth/me", response=UserOut, auth=auth, tags=['Auth'])
def get_current_user(request):
    """MONOLITHIC: Get current user inline"""

    # ====== GET USER FROM AUTH (inline) ======
    user = request.auth

    # ====== FORMAT RESPONSE (inline) ======
    return {"id": user.id, "email": user.email, "name": user.name}


# ============================================================================
# BOARD ENDPOINTS
# ============================================================================

@router.get("/boards/", response=ListType[BoardOut], auth=auth, tags=['Boards'])
def list_boards(request):
    """MONOLITHIC: List all boards where user is member - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== GET BOARD IDS WHERE USER IS MEMBER (inline) ======
    board_ids = BoardMember.objects.filter(user=user).values_list('board_id', flat=True)

    # ====== GET BOARDS (inline) ======
    boards = Board.objects.filter(id__in=board_ids).select_related('owner')

    # ====== FORMAT RESPONSE (inline) ======
    return [
        {
            "id": b.id,
            "title": b.title,
            "owner": {"id": b.owner.id, "name": b.owner.name},
            "created_at": b.created_at
        }
        for b in boards
    ]


@router.post("/boards/", response=BoardOut, auth=auth, tags=['Boards'])
def create_board(request, data: BoardIn):
    """MONOLITHIC: Create board - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== VALIDATION (inline) ======
    if not data.title or not data.title.strip():
        raise HttpError(400, "Title is required")
    if len(data.title) > 200:
        raise HttpError(400, "Title too long")

    # ====== CREATE BOARD (inline) ======
    board = Board.objects.create(
        title=data.title,
        owner=user
    )

    # ====== ADD USER AS ADMIN MEMBER (inline) ======
    BoardMember.objects.create(
        board=board,
        user=user,
        role='admin'
    )

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "id": board.id,
        "title": board.title,
        "owner": {"id": board.owner.id, "name": board.owner.name},
        "created_at": board.created_at
    }


@router.get("/boards/{board_id}", response=BoardDetailOut, auth=auth, tags=['Boards'])
def get_board(request, board_id: int):
    """MONOLITHIC: Get board detail - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK BOARD EXISTS (inline) ======
    try:
        board = Board.objects.select_related('owner').get(id=board_id)
    except Board.DoesNotExist:
        raise HttpError(404, "Board not found")

    # ====== CHECK USER IS MEMBER (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== GET MEMBERS (inline) ======
    members = BoardMember.objects.filter(board=board).select_related('user')

    # ====== GET LISTS WITH TASKS (inline) ======
    lists = List.objects.filter(board=board).prefetch_related('tasks')

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "id": board.id,
        "title": board.title,
        "owner": {"id": board.owner.id, "name": board.owner.name},
        "members": [
            {
                "id": m.id,
                "user": {"id": m.user.id, "email": m.user.email, "name": m.user.name},
                "role": m.role
            }
            for m in members
        ],
        "lists": [
            {
                "id": lst.id,
                "title": lst.title,
                "position": lst.position,
                "tasks": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "description": t.description,
                        "position": t.position,
                        "priority": t.priority,
                        "assignee_id": t.assignee_id,
                        "due_date": str(t.due_date) if t.due_date else None
                    }
                    for t in lst.tasks.all()
                ]
            }
            for lst in lists
        ]
    }


@router.put("/boards/{board_id}", response=BoardOut, auth=auth, tags=['Boards'])
def update_board(request, board_id: int, data: BoardIn):
    """MONOLITHIC: Update board - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK BOARD EXISTS (inline) ======
    try:
        board = Board.objects.select_related('owner').get(id=board_id)
    except Board.DoesNotExist:
        raise HttpError(404, "Board not found")

    # ====== CHECK USER IS ADMIN (inline, not a helper function) ======
    member = BoardMember.objects.filter(board_id=board_id, user=user).first()
    if not member or member.role != 'admin':
        raise HttpError(403, "Admin access required")

    # ====== VALIDATION (inline) ======
    if not data.title or not data.title.strip():
        raise HttpError(400, "Title is required")
    if len(data.title) > 200:
        raise HttpError(400, "Title too long")

    # ====== UPDATE BOARD (inline) ======
    board.title = data.title
    board.save()

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "id": board.id,
        "title": board.title,
        "owner": {"id": board.owner.id, "name": board.owner.name},
        "created_at": board.created_at
    }


@router.delete("/boards/{board_id}", auth=auth, tags=['Boards'])
def delete_board(request, board_id: int):
    """MONOLITHIC: Delete board - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK BOARD EXISTS (inline) ======
    try:
        board = Board.objects.get(id=board_id)
    except Board.DoesNotExist:
        raise HttpError(404, "Board not found")

    # ====== CHECK USER IS OWNER (inline, not a helper function) ======
    if board.owner_id != user.id:
        raise HttpError(403, "Owner access required")

    # ====== DELETE BOARD (inline) ======
    board.delete()

    # ====== FORMAT RESPONSE (inline) ======
    return {"success": True}


@router.post("/boards/{board_id}/members", response=MemberOut, auth=auth, tags=['Boards'])
def add_member(request, board_id: int, data: AddMemberIn):
    """MONOLITHIC: Add member to board - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK BOARD EXISTS (inline) ======
    try:
        board = Board.objects.get(id=board_id)
    except Board.DoesNotExist:
        raise HttpError(404, "Board not found")

    # ====== CHECK USER IS ADMIN (inline, not a helper function) ======
    member = BoardMember.objects.filter(board_id=board_id, user=user).first()
    if not member or member.role != 'admin':
        raise HttpError(403, "Admin access required")

    # ====== FIND USER TO ADD (inline) ======
    try:
        new_user = User.objects.get(email=data.email)
    except User.DoesNotExist:
        raise HttpError(404, "User not found")

    # ====== CHECK NOT ALREADY MEMBER (inline) ======
    existing = BoardMember.objects.filter(board_id=board_id, user=new_user).exists()
    if existing:
        raise HttpError(400, "User is already a member")

    # ====== VALIDATE ROLE (inline) ======
    role = data.role if data.role in ['admin', 'member'] else 'member'

    # ====== CREATE MEMBERSHIP (inline) ======
    new_member = BoardMember.objects.create(
        board_id=board_id,
        user=new_user,
        role=role
    )

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "id": new_member.id,
        "user": {
            "id": new_member.user.id,
            "email": new_member.user.email,
            "name": new_member.user.name
        },
        "role": new_member.role
    }


@router.delete("/boards/{board_id}/members/{user_id}", auth=auth, tags=['Boards'])
def remove_member(request, board_id: int, user_id: int):
    """MONOLITHIC: Remove member from board - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK BOARD EXISTS (inline) ======
    try:
        board = Board.objects.get(id=board_id)
    except Board.DoesNotExist:
        raise HttpError(404, "Board not found")

    # ====== CHECK USER IS ADMIN (inline, not a helper function) ======
    member = BoardMember.objects.filter(board_id=board_id, user=user).first()
    if not member or member.role != 'admin':
        raise HttpError(403, "Admin access required")

    # ====== CHECK NOT REMOVING OWNER (inline) ======
    if board.owner_id == user_id:
        raise HttpError(400, "Cannot remove the board owner")

    # ====== FIND MEMBER TO REMOVE (inline) ======
    target_member = BoardMember.objects.filter(board_id=board_id, user_id=user_id).first()
    if not target_member:
        raise HttpError(404, "Member not found")

    # ====== DELETE MEMBERSHIP (inline) ======
    target_member.delete()

    # ====== FORMAT RESPONSE (inline) ======
    return {"success": True}


# ============================================================================
# LIST ENDPOINTS
# ============================================================================

@router.post("/boards/{board_id}/lists", response=ListOut, auth=auth, tags=['Lists'])
def create_list(request, board_id: int, data: ListIn):
    """MONOLITHIC: Create list - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK BOARD EXISTS (inline) ======
    try:
        board = Board.objects.get(id=board_id)
    except Board.DoesNotExist:
        raise HttpError(404, "Board not found")

    # ====== CHECK USER IS MEMBER (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== VALIDATION (inline) ======
    if not data.title or not data.title.strip():
        raise HttpError(400, "Title is required")
    if len(data.title) > 200:
        raise HttpError(400, "Title too long")

    # ====== CALCULATE POSITION (inline) ======
    max_pos = List.objects.filter(board_id=board_id).aggregate(max=Max('position'))['max']
    new_position = (max_pos or -1) + 1

    # ====== CREATE LIST (inline) ======
    lst = List.objects.create(
        title=data.title,
        board=board,
        position=new_position
    )

    # ====== FORMAT RESPONSE (inline) ======
    return {"id": lst.id, "title": lst.title, "position": lst.position}


@router.put("/boards/lists/{list_id}", response=ListOut, auth=auth, tags=['Lists'])
def update_list(request, list_id: int, data: ListIn):
    """MONOLITHIC: Update list - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK LIST EXISTS (inline) ======
    try:
        lst = List.objects.get(id=list_id)
    except List.DoesNotExist:
        raise HttpError(404, "List not found")

    # ====== CHECK USER IS MEMBER (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=lst.board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== VALIDATION (inline) ======
    if not data.title or not data.title.strip():
        raise HttpError(400, "Title is required")
    if len(data.title) > 200:
        raise HttpError(400, "Title too long")

    # ====== UPDATE LIST (inline) ======
    lst.title = data.title
    lst.save()

    # ====== FORMAT RESPONSE (inline) ======
    return {"id": lst.id, "title": lst.title, "position": lst.position}


@router.delete("/boards/lists/{list_id}", auth=auth, tags=['Lists'])
def delete_list(request, list_id: int):
    """MONOLITHIC: Delete list - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK LIST EXISTS (inline) ======
    try:
        lst = List.objects.get(id=list_id)
    except List.DoesNotExist:
        raise HttpError(404, "List not found")

    # ====== CHECK USER IS MEMBER (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=lst.board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== DELETE LIST AND TASKS (inline) ======
    lst.delete()

    # ====== FORMAT RESPONSE (inline) ======
    return {"success": True}


# ============================================================================
# TASK ENDPOINTS
# ============================================================================

@router.post("/lists/{list_id}/tasks", response=TaskOut, auth=auth, tags=['Tasks'])
def create_task(request, list_id: int, data: TaskIn):
    """MONOLITHIC: Create task - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK LIST EXISTS (inline) ======
    try:
        lst = List.objects.get(id=list_id)
    except List.DoesNotExist:
        raise HttpError(404, "List not found")

    # ====== CHECK USER IS MEMBER (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=lst.board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== VALIDATION (inline) ======
    if not data.title or not data.title.strip():
        raise HttpError(400, "Title is required")
    if len(data.title) > 500:
        raise HttpError(400, "Title too long")

    if data.priority is not None and data.priority not in ALLOWED_TASK_PRIORITIES:
        raise HttpError(400, "Invalid priority. Must be low, medium, or high")

    # ====== CALCULATE POSITION (inline) ======
    max_pos = Task.objects.filter(list_id=list_id).aggregate(max=Max('position'))['max']
    new_position = (max_pos or -1) + 1

    # ====== CREATE TASK (inline) ======
    task = Task.objects.create(
        title=data.title.strip(),
        description=data.description,
        list_id=list_id,
        position=new_position,
        priority=data.priority or 'medium'
    )

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "position": task.position,
        "list_id": task.list_id,
        "priority": task.priority,
        "assignee_id": task.assignee_id,
        "due_date": str(task.due_date) if task.due_date else None,
        "created_at": task.created_at
    }


@router.get("/tasks/{task_id}", response=TaskOut, auth=auth, tags=['Tasks'])
def get_task(request, task_id: int):
    """MONOLITHIC: Get task - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK TASK EXISTS (inline) ======
    try:
        task = Task.objects.select_related('list').get(id=task_id)
    except Task.DoesNotExist:
        raise HttpError(404, "Task not found")

    # ====== CHECK USER IS MEMBER (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=task.list.board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "position": task.position,
        "list_id": task.list_id,
        "priority": task.priority,
        "assignee_id": task.assignee_id,
        "due_date": str(task.due_date) if task.due_date else None,
        "created_at": task.created_at
    }


@router.put("/tasks/{task_id}", response=TaskOut, auth=auth, tags=['Tasks'])
def update_task(request, task_id: int, data: TaskUpdateIn):
    """MONOLITHIC: Update task - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK TASK EXISTS (inline) ======
    try:
        task = Task.objects.select_related('list').get(id=task_id)
    except Task.DoesNotExist:
        raise HttpError(404, "Task not found")

    # ====== CHECK USER IS MEMBER (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=task.list.board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== UPDATE FIELDS (inline) ======
    if data.title is not None:
        if not data.title.strip():
            raise HttpError(400, "Title cannot be empty")
        if len(data.title) > 500:
            raise HttpError(400, "Title too long")
        task.title = data.title.strip()

    if data.description is not None:
        task.description = data.description

    if data.assignee_id is not None:
        if data.assignee_id == 0:
            task.assignee_id = None
        else:
            task.assignee_id = data.assignee_id

    if data.due_date is not None:
        if data.due_date == '':
            task.due_date = None
        else:
            try:
                task.due_date = datetime.strptime(data.due_date, '%Y-%m-%d').date()
            except ValueError:
                raise HttpError(400, "Invalid date format. Use YYYY-MM-DD")

    if data.priority is not None:
        if data.priority not in ALLOWED_TASK_PRIORITIES:
            raise HttpError(400, "Invalid priority. Must be low, medium, or high")
        task.priority = data.priority

    # ====== SAVE TASK (inline) ======
    task.save()

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "position": task.position,
        "list_id": task.list_id,
        "priority": task.priority,
        "assignee_id": task.assignee_id,
        "due_date": str(task.due_date) if task.due_date else None,
        "created_at": task.created_at
    }


@router.delete("/tasks/{task_id}", auth=auth, tags=['Tasks'])
def delete_task(request, task_id: int):
    """MONOLITHIC: Delete task - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK TASK EXISTS (inline) ======
    try:
        task = Task.objects.select_related('list').get(id=task_id)
    except Task.DoesNotExist:
        raise HttpError(404, "Task not found")

    # ====== CHECK USER IS MEMBER (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=task.list.board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== DELETE TASK (inline) ======
    task.delete()

    # ====== FORMAT RESPONSE (inline) ======
    return {"success": True}


@router.put("/tasks/{task_id}/move", response=TaskOut, auth=auth, tags=['Tasks'])
def move_task(request, task_id: int, data: TaskMoveIn):
    """MONOLITHIC: Move task - all logic inline"""

    # ====== GET USER (inline) ======
    user = request.auth

    # ====== CHECK TASK EXISTS (inline) ======
    try:
        task = Task.objects.select_related('list').get(id=task_id)
    except Task.DoesNotExist:
        raise HttpError(404, "Task not found")

    # ====== CHECK USER IS MEMBER OF SOURCE BOARD (inline, not a helper function) ======
    is_member = BoardMember.objects.filter(board_id=task.list.board_id, user=user).exists()
    if not is_member:
        raise HttpError(403, "Not a board member")

    # ====== CHECK TARGET LIST EXISTS (inline) ======
    try:
        new_list = List.objects.get(id=data.list_id)
    except List.DoesNotExist:
        raise HttpError(404, "Target list not found")

    # ====== CHECK USER IS MEMBER OF TARGET BOARD (inline, not a helper function) ======
    is_target_member = BoardMember.objects.filter(board_id=new_list.board_id, user=user).exists()
    if not is_target_member:
        raise HttpError(403, "Not a member of target board")

    # ====== CALCULATE POSITION CHANGES (inline) ======
    old_list_id = task.list_id
    old_position = task.position
    new_position = data.position

    # ====== REORDER TASKS (inline) ======
    if old_list_id == data.list_id:
        # Moving within same list
        if old_position < new_position:
            # Moving down: shift tasks between old and new position up
            Task.objects.filter(
                list_id=old_list_id,
                position__gt=old_position,
                position__lte=new_position
            ).update(position=F('position') - 1)
        elif old_position > new_position:
            # Moving up: shift tasks between new and old position down
            Task.objects.filter(
                list_id=old_list_id,
                position__gte=new_position,
                position__lt=old_position
            ).update(position=F('position') + 1)
    else:
        # Moving to different list
        # Close gap in source list
        Task.objects.filter(
            list_id=old_list_id,
            position__gt=old_position
        ).update(position=F('position') - 1)

        # Make room in target list
        Task.objects.filter(
            list_id=data.list_id,
            position__gte=new_position
        ).update(position=F('position') + 1)

    # ====== UPDATE TASK (inline) ======
    task.list_id = data.list_id
    task.position = new_position
    task.save()

    # ====== FORMAT RESPONSE (inline) ======
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "position": task.position,
        "list_id": task.list_id,
        "priority": task.priority,
        "assignee_id": task.assignee_id,
        "due_date": str(task.due_date) if task.due_date else None,
        "created_at": task.created_at
    }

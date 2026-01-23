from ninja import Schema
from datetime import datetime
from typing import Optional, List as ListType


# Auth schemas
class RegisterIn(Schema):
    email: str
    password: str
    name: str


class LoginIn(Schema):
    email: str
    password: str


class UserOut(Schema):
    id: int
    email: str
    name: str


class AuthResponse(Schema):
    user: UserOut
    token: str


# Board schemas
class BoardIn(Schema):
    title: str


class OwnerOut(Schema):
    id: int
    name: str


class BoardOut(Schema):
    id: int
    title: str
    owner: OwnerOut
    created_at: datetime


class MemberUserOut(Schema):
    id: int
    email: str
    name: str


class MemberOut(Schema):
    id: int
    user: MemberUserOut
    role: str


class AddMemberIn(Schema):
    email: str
    role: str = 'member'


# List schemas
class ListIn(Schema):
    title: str


class ListOut(Schema):
    id: int
    title: str
    position: int


class TaskOutBrief(Schema):
    id: int
    title: str
    description: Optional[str] = None
    position: int
    priority: str
    assignee_id: Optional[int] = None
    due_date: Optional[str] = None


class ListWithTasksOut(Schema):
    id: int
    title: str
    position: int
    tasks: ListType[TaskOutBrief]


class BoardDetailOut(Schema):
    id: int
    title: str
    owner: OwnerOut
    members: ListType[MemberOut]
    lists: ListType[ListWithTasksOut]


# Task schemas
class TaskIn(Schema):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = None


class TaskUpdateIn(Schema):
    title: Optional[str] = None
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    due_date: Optional[str] = None
    priority: Optional[str] = None


class TaskMoveIn(Schema):
    list_id: int
    position: int


class TaskOut(Schema):
    id: int
    title: str
    description: Optional[str] = None
    position: int
    list_id: int
    priority: str
    assignee_id: Optional[int] = None
    due_date: Optional[str] = None
    created_at: datetime

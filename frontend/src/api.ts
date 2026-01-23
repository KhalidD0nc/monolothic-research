import axios from 'axios';
import { AuthResponse, User, Board, BoardDetail, List, Task, Member } from './types';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth
export const register = async (email: string, password: string, name: string): Promise<AuthResponse> => {
  const response = await api.post('/auth/register', { email, password, name });
  return response.data;
};

export const login = async (email: string, password: string): Promise<AuthResponse> => {
  const response = await api.post('/auth/login', { email, password });
  return response.data;
};

export const getMe = async (): Promise<User> => {
  const response = await api.get('/auth/me');
  return response.data;
};

// Boards
export const getBoards = async (): Promise<Board[]> => {
  const response = await api.get('/boards/');
  return response.data;
};

export const createBoard = async (title: string): Promise<Board> => {
  const response = await api.post('/boards/', { title });
  return response.data;
};

export const getBoard = async (id: number): Promise<BoardDetail> => {
  const response = await api.get(`/boards/${id}`);
  return response.data;
};

export const updateBoard = async (id: number, title: string): Promise<Board> => {
  const response = await api.put(`/boards/${id}`, { title });
  return response.data;
};

export const deleteBoard = async (id: number): Promise<void> => {
  await api.delete(`/boards/${id}`);
};

export const addMember = async (boardId: number, email: string, role: string = 'member'): Promise<Member> => {
  const response = await api.post(`/boards/${boardId}/members`, { email, role });
  return response.data;
};

export const removeMember = async (boardId: number, userId: number): Promise<void> => {
  await api.delete(`/boards/${boardId}/members/${userId}`);
};

// Lists
export const createList = async (boardId: number, title: string): Promise<List> => {
  const response = await api.post(`/boards/${boardId}/lists`, { title });
  return response.data;
};

export const updateList = async (listId: number, title: string): Promise<List> => {
  const response = await api.put(`/boards/lists/${listId}`, { title });
  return response.data;
};

export const deleteList = async (listId: number): Promise<void> => {
  await api.delete(`/boards/lists/${listId}`);
};

// Tasks
export const createTask = async (
  listId: number,
  title: string,
  description?: string,
  priority?: 'low' | 'medium' | 'high'
): Promise<Task> => {
  const response = await api.post(`/lists/${listId}/tasks`, { title, description, priority });
  return response.data;
};

export const getTask = async (taskId: number): Promise<Task> => {
  const response = await api.get(`/tasks/${taskId}`);
  return response.data;
};

export const updateTask = async (
  taskId: number,
  data: {
    title?: string;
    description?: string;
    assignee_id?: number;
    due_date?: string;
    priority?: 'low' | 'medium' | 'high';
  }
): Promise<Task> => {
  const response = await api.put(`/tasks/${taskId}`, data);
  return response.data;
};

export const deleteTask = async (taskId: number): Promise<void> => {
  await api.delete(`/tasks/${taskId}`);
};

export const moveTask = async (taskId: number, listId: number, position: number): Promise<Task> => {
  const response = await api.put(`/tasks/${taskId}/move`, { list_id: listId, position });
  return response.data;
};

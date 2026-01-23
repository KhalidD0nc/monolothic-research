import React, { useState } from 'react';
import { Droppable } from '@hello-pangea/dnd';
import { List, Task, Member } from '../types';
import TaskCard from './TaskCard';
import { createTask, deleteList, updateList } from '../api';

interface ListColumnProps {
  list: List;
  members: Member[];
  onTaskClick: (task: Task) => void;
  onListUpdate: () => void;
}

const ListColumn: React.FC<ListColumnProps> = ({
  list,
  members,
  onTaskClick,
  onListUpdate,
}) => {
  const [newTaskTitle, setNewTaskTitle] = useState('');
  const [isAddingTask, setIsAddingTask] = useState(false);
  const [isEditingTitle, setIsEditingTitle] = useState(false);
  const [editTitle, setEditTitle] = useState(list.title);
  const [loading, setLoading] = useState(false);

  const handleAddTask = async () => {
    if (!newTaskTitle.trim()) return;
    setLoading(true);
    try {
      await createTask(list.id, newTaskTitle, undefined, 'medium');
      setNewTaskTitle('');
      setIsAddingTask(false);
      onListUpdate();
    } catch (err) {
      console.error('Failed to create task:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateTitle = async () => {
    if (!editTitle.trim() || editTitle === list.title) {
      setIsEditingTitle(false);
      setEditTitle(list.title);
      return;
    }
    setLoading(true);
    try {
      await updateList(list.id, editTitle);
      setIsEditingTitle(false);
      onListUpdate();
    } catch (err) {
      console.error('Failed to update list:', err);
      setEditTitle(list.title);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteList = async () => {
    if (!window.confirm('Delete this list and all its tasks?')) return;
    try {
      await deleteList(list.id);
      onListUpdate();
    } catch (err) {
      console.error('Failed to delete list:', err);
    }
  };

  return (
    <div className="bg-gray-200 rounded-lg p-3 w-72 flex-shrink-0">
      <div className="flex justify-between items-center mb-3">
        {isEditingTitle ? (
          <input
            type="text"
            value={editTitle}
            onChange={(e) => setEditTitle(e.target.value)}
            onBlur={handleUpdateTitle}
            onKeyDown={(e) => e.key === 'Enter' && handleUpdateTitle()}
            className="flex-1 px-2 py-1 rounded border focus:outline-none focus:ring-2 focus:ring-blue-500"
            autoFocus
          />
        ) : (
          <h3
            className="font-semibold text-gray-700 cursor-pointer hover:text-blue-600"
            onClick={() => setIsEditingTitle(true)}
          >
            {list.title}
          </h3>
        )}
        <button
          onClick={handleDeleteList}
          className="text-gray-500 hover:text-red-500 ml-2"
        >
          &times;
        </button>
      </div>

      <Droppable droppableId={`list-${list.id}`}>
        {(provided, snapshot) => (
          <div
            ref={provided.innerRef}
            {...provided.droppableProps}
            className={`min-h-[100px] ${
              snapshot.isDraggingOver ? 'bg-blue-100 rounded' : ''
            }`}
          >
            {list.tasks.map((task, index) => (
              <TaskCard
                key={task.id}
                task={task}
                index={index}
                members={members}
                onClick={() => onTaskClick(task)}
              />
            ))}
            {provided.placeholder}
          </div>
        )}
      </Droppable>

      {isAddingTask ? (
        <div className="mt-2">
          <input
            type="text"
            value={newTaskTitle}
            onChange={(e) => setNewTaskTitle(e.target.value)}
            placeholder="Enter task title..."
            className="w-full px-3 py-2 rounded border focus:outline-none focus:ring-2 focus:ring-blue-500"
            onKeyDown={(e) => e.key === 'Enter' && handleAddTask()}
            autoFocus
          />
          <div className="flex gap-2 mt-2">
            <button
              onClick={handleAddTask}
              disabled={loading}
              className="px-3 py-1 bg-blue-500 text-white rounded hover:bg-blue-600 disabled:opacity-50"
            >
              Add
            </button>
            <button
              onClick={() => {
                setIsAddingTask(false);
                setNewTaskTitle('');
              }}
              className="px-3 py-1 border rounded hover:bg-gray-100"
            >
              Cancel
            </button>
          </div>
        </div>
      ) : (
        <button
          onClick={() => setIsAddingTask(true)}
          className="w-full mt-2 py-2 text-gray-600 hover:bg-gray-300 rounded transition-colors"
        >
          + Add Task
        </button>
      )}
    </div>
  );
};

export default ListColumn;

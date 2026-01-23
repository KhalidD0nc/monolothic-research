import React from 'react';
import { Draggable } from '@hello-pangea/dnd';
import { Task, Member } from '../types';

interface TaskCardProps {
  task: Task;
  index: number;
  members: Member[];
  onClick: () => void;
}

const TaskCard: React.FC<TaskCardProps> = ({ task, index, members, onClick }) => {
  const assignee = task.assignee_id
    ? members.find((m) => m.user.id === task.assignee_id)?.user
    : null;
  const priorityStyles: Record<Task['priority'], string> = {
    low: 'bg-gray-100 text-gray-700',
    medium: 'bg-yellow-100 text-yellow-800',
    high: 'bg-red-100 text-red-700',
  };

  return (
    <Draggable draggableId={`task-${task.id}`} index={index}>
      {(provided, snapshot) => (
        <div
          ref={provided.innerRef}
          {...provided.draggableProps}
          {...provided.dragHandleProps}
          onClick={onClick}
          className={`p-3 mb-2 bg-white rounded shadow cursor-pointer hover:bg-gray-50 ${
            snapshot.isDragging ? 'shadow-lg ring-2 ring-blue-500' : ''
          }`}
        >
          <div className="flex items-center justify-between mb-1">
            <h4 className="font-medium text-gray-800">{task.title}</h4>
            <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${priorityStyles[task.priority]}`}>
              {task.priority}
            </span>
          </div>
          {task.description && (
            <p className="text-gray-600 text-sm mb-2 line-clamp-2">
              {task.description}
            </p>
          )}
          <div className="flex justify-between items-center text-xs text-gray-500">
            {assignee && (
              <span className="bg-blue-100 text-blue-700 px-2 py-1 rounded">
                {assignee.name}
              </span>
            )}
            {task.due_date && (
              <span className="bg-yellow-100 text-yellow-700 px-2 py-1 rounded">
                {task.due_date}
              </span>
            )}
          </div>
        </div>
      )}
    </Draggable>
  );
};

export default TaskCard;

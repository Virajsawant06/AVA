'use client';

import { CommandEntry } from '../types';

interface CommandHistoryProps {
  commands: CommandEntry[];
  maxEntries?: number;
}

export default function CommandHistory({ commands, maxEntries = 10 }: CommandHistoryProps) {
  const getStatusIcon = (status: CommandEntry['status']) => {
    switch (status) {
      case 'listening':
        return '🎤';
      case 'processing':
        return '⚡';
      case 'executing':
        return '⚙️';
      case 'completed':
        return '✅';
      case 'error':
        return '❌';
      default:
        return '❓';
    }
  };

  const getStatusColor = (status: CommandEntry['status']) => {
    switch (status) {
      case 'listening':
        return 'text-blue-600 bg-blue-50';
      case 'processing':
        return 'text-yellow-600 bg-yellow-50';
      case 'executing':
        return 'text-orange-600 bg-orange-50';
      case 'completed':
        return 'text-green-600 bg-green-50';
      case 'error':
        return 'text-red-600 bg-red-50';
      default:
        return 'text-gray-600 bg-gray-50';
    }
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('en-US', { 
      hour12: false, 
      hour: '2-digit', 
      minute: '2-digit', 
      second: '2-digit' 
    });
  };

  const displayCommands = commands.slice(-maxEntries).reverse();

  return (
    <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 bg-gray-50 border-b border-gray-200">
        <h3 className="text-sm font-medium text-ava-dark">Command History</h3>
      </div>
      
      <div className="max-h-96 overflow-y-auto">
        {displayCommands.length === 0 ? (
          <div className="p-4 text-center text-gray-500 text-sm">
            No commands yet. Start by clicking the microphone button.
          </div>
        ) : (
          <div className="divide-y divide-gray-100">
            {displayCommands.map((entry) => (
              <div key={entry.id} className="p-4 hover:bg-gray-50 transition-colors duration-150">
                <div className="flex items-start space-x-3">
                  {/* Status indicator */}
                  <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium transition-all duration-200 ${getStatusColor(entry.status)}`}>
                    {getStatusIcon(entry.status)}
                  </div>
                  
                  {/* Command details */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium text-ava-dark truncate">
                        {entry.command || 'Listening...'}
                      </p>
                      <span className="text-xs text-gray-500 flex-shrink-0 ml-2">
                        {formatTime(entry.timestamp)}
                      </span>
                    </div>
                    
                    {entry.response && (
                      <p className="mt-1 text-xs text-gray-600 line-clamp-2">
                        {entry.response}
                      </p>
                    )}
                    
                    {entry.executionTime && (
                      <p className="mt-1 text-xs text-gray-500">
                        Executed in {entry.executionTime}ms
                      </p>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
'use client';

import { useState, useEffect, useRef } from 'react';

export interface LogEntry {
  id: string;
  timestamp: Date;
  level: 'info' | 'warn' | 'error' | 'debug';
  component: string;
  message: string;
}

interface LogStreamProps {
  logs: LogEntry[];
  maxEntries?: number;
  autoScroll?: boolean;
}

export default function LogStream({ logs, maxEntries = 100, autoScroll = true }: LogStreamProps) {
  const [isAutoScrollEnabled, setIsAutoScrollEnabled] = useState(autoScroll);
  const logContainerRef = useRef<HTMLDivElement>(null);
  const lastLogCountRef = useRef(logs.length);

  const getLevelIcon = (level: LogEntry['level']) => {
    switch (level) {
      case 'info':
        return 'ℹ️';
      case 'warn':
        return '⚠️';
      case 'error':
        return '❌';
      case 'debug':
        return '🔍';
      default:
        return '📝';
    }
  };

  const getLevelColor = (level: LogEntry['level']) => {
    switch (level) {
      case 'info':
        return 'text-blue-600 bg-blue-50';
      case 'warn':
        return 'text-yellow-600 bg-yellow-50';
      case 'error':
        return 'text-red-600 bg-red-50';
      case 'debug':
        return 'text-gray-600 bg-gray-50';
      default:
        return 'text-gray-600 bg-gray-50';
    }
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('en-US', { 
      hour12: false, 
      hour: '2-digit', 
      minute: '2-digit', 
      second: '2-digit',
      fractionalSecondDigits: 3
    });
  };

  // Auto-scroll to bottom when new logs arrive
  useEffect(() => {
    if (isAutoScrollEnabled && logs.length > lastLogCountRef.current && logContainerRef.current) {
      logContainerRef.current.scrollTop = logContainerRef.current.scrollHeight;
    }
    lastLogCountRef.current = logs.length;
  }, [logs, isAutoScrollEnabled]);

  // Handle manual scroll to detect if user scrolled up
  const handleScroll = () => {
    if (logContainerRef.current) {
      const { scrollTop, scrollHeight, clientHeight } = logContainerRef.current;
      const isAtBottom = scrollTop + clientHeight >= scrollHeight - 10; // 10px tolerance
      setIsAutoScrollEnabled(isAtBottom);
    }
  };

  const displayLogs = logs.slice(-maxEntries);

  return (
    <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 bg-gray-50 border-b border-gray-200 flex items-center justify-between">
        <h3 className="text-sm font-medium text-ava-dark">System Logs</h3>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setIsAutoScrollEnabled(!isAutoScrollEnabled)}
            className={`text-xs px-2 py-1 rounded transition-colors ${
              isAutoScrollEnabled 
                ? 'bg-green-100 text-green-700 hover:bg-green-200' 
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Auto-scroll {isAutoScrollEnabled ? 'ON' : 'OFF'}
          </button>
          <span className="text-xs text-gray-500">
            {displayLogs.length} entries
          </span>
        </div>
      </div>
      
      <div 
        ref={logContainerRef}
        onScroll={handleScroll}
        className="max-h-64 overflow-y-auto font-mono text-xs"
      >
        {displayLogs.length === 0 ? (
          <div className="p-4 text-center text-gray-500">
            No logs yet. System logs will appear here in real-time.
          </div>
        ) : (
          <div className="divide-y divide-gray-100">
            {displayLogs.map((entry) => (
              <div key={entry.id} className="p-2 hover:bg-gray-50 transition-colors duration-150">
                <div className="flex items-start space-x-2">
                  {/* Level indicator */}
                  <div className={`flex-shrink-0 w-6 h-6 rounded flex items-center justify-center text-xs ${getLevelColor(entry.level)}`}>
                    {getLevelIcon(entry.level)}
                  </div>
                  
                  {/* Log details */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className="text-gray-500 text-xs">
                        {formatTime(entry.timestamp)}
                      </span>
                      <span className="text-blue-600 text-xs font-medium">
                        [{entry.component}]
                      </span>
                    </div>
                    <p className="text-gray-800 text-xs leading-relaxed break-words">
                      {entry.message}
                    </p>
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
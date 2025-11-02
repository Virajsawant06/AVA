'use client';

import { ComponentStatus } from '../types';

interface StatusIndicatorProps {
  label: string;
  status: ComponentStatus;
  className?: string;
}

export default function StatusIndicator({ label, status, className = '' }: StatusIndicatorProps) {
  const getStatusStyles = () => {
    switch (status) {
      case 'active':
        return 'bg-green-500 border-green-600 text-green-700';
      case 'inactive':
        return 'bg-gray-400 border-gray-500 text-gray-600';
      case 'error':
        return 'bg-red-500 border-red-600 text-red-700';
      case 'loading':
        return 'bg-yellow-500 border-yellow-600 text-yellow-700 loading-pulse';
      default:
        return 'bg-gray-400 border-gray-500 text-gray-600';
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'active':
        return 'Online';
      case 'inactive':
        return 'Offline';
      case 'error':
        return 'Error';
      case 'loading':
        return 'Loading';
      default:
        return 'Unknown';
    }
  };

  return (
    <div className={`flex items-center space-x-3 p-3 rounded-lg bg-white border transition-all duration-200 ${className}`}>
      {/* Status dot */}
      <div className="relative">
        <div className={`w-3 h-3 rounded-full border-2 transition-all duration-200 ${getStatusStyles()}`} />
        {status === 'loading' && (
          <div className="absolute inset-0 w-3 h-3 rounded-full bg-yellow-400 loading-pulse" />
        )}
      </div>
      
      {/* Label and status */}
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-ava-dark truncate">{label}</p>
        <p className={`text-xs transition-colors duration-200 ${
          status === 'active' ? 'text-green-600' :
          status === 'error' ? 'text-red-600' :
          status === 'loading' ? 'text-yellow-600' :
          'text-gray-500'
        }`}>
          {getStatusText()}
        </p>
      </div>
    </div>
  );
}
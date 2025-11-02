'use client';

interface ConnectionStatusProps {
  status: 'connecting' | 'connected' | 'disconnected' | 'error';
  onReconnect?: () => void;
}

export default function ConnectionStatus({ status, onReconnect }: ConnectionStatusProps) {
  const getStatusConfig = () => {
    switch (status) {
      case 'connected':
        return {
          color: 'text-green-600 bg-green-50 border-green-200',
          icon: '🟢',
          text: 'Connected',
          description: 'Real-time updates active'
        };
      case 'connecting':
        return {
          color: 'text-yellow-600 bg-yellow-50 border-yellow-200',
          icon: '🟡',
          text: 'Connecting...',
          description: 'Establishing connection'
        };
      case 'disconnected':
        return {
          color: 'text-gray-600 bg-gray-50 border-gray-200',
          icon: '⚪',
          text: 'Disconnected',
          description: 'No real-time updates'
        };
      case 'error':
        return {
          color: 'text-red-600 bg-red-50 border-red-200',
          icon: '🔴',
          text: 'Connection Error',
          description: 'Failed to connect'
        };
      default:
        return {
          color: 'text-gray-600 bg-gray-50 border-gray-200',
          icon: '❓',
          text: 'Unknown',
          description: 'Status unknown'
        };
    }
  };

  const config = getStatusConfig();

  return (
    <div className={`p-3 rounded-lg border transition-all duration-200 ${config.color}`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <span className="text-sm">{config.icon}</span>
          <div>
            <p className="text-sm font-medium">{config.text}</p>
            <p className="text-xs opacity-75">{config.description}</p>
          </div>
        </div>
        
        {(status === 'disconnected' || status === 'error') && onReconnect && (
          <button
            onClick={onReconnect}
            className="text-xs px-2 py-1 rounded bg-white border border-current hover:bg-opacity-50 transition-colors"
          >
            Reconnect
          </button>
        )}
      </div>
    </div>
  );
}
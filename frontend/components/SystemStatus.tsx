'use client';

import StatusIndicator from './StatusIndicator';
import { SystemStatus as SystemStatusType } from '../types';

interface SystemStatusProps extends SystemStatusType {}

export default function SystemStatus({
  voiceModule,
  llmModule,
  fastapiServer,
  nodeController
}: SystemStatusProps) {
  const allActive = [voiceModule, llmModule, fastapiServer, nodeController].every(
    status => status === 'active'
  );

  const hasError = [voiceModule, llmModule, fastapiServer, nodeController].some(
    status => status === 'error'
  );

  const getOverallStatus = () => {
    if (hasError) return 'error';
    if (allActive) return 'active';
    return 'loading';
  };

  const getOverallStatusText = () => {
    if (hasError) return 'System Error';
    if (allActive) return 'All Systems Online';
    return 'Starting Up...';
  };

  const getOverallStatusColor = () => {
    if (hasError) return 'text-red-600 bg-red-50 border-red-200';
    if (allActive) return 'text-green-600 bg-green-50 border-green-200';
    return 'text-yellow-600 bg-yellow-50 border-yellow-200';
  };

  return (
    <div className="space-y-4">
      {/* Overall status header */}
      <div className={`p-4 rounded-lg border transition-all duration-200 ${getOverallStatusColor()}`}>
        <div className="flex items-center space-x-3">
          <div className={`w-4 h-4 rounded-full transition-all duration-200 ${
            hasError ? 'bg-red-500' :
            allActive ? 'bg-green-500' :
            'bg-yellow-500 loading-pulse'
          }`} />
          <h2 className="text-lg font-semibold">
            {getOverallStatusText()}
          </h2>
        </div>
      </div>

      {/* Individual component status */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        <StatusIndicator
          label="Voice Module"
          status={voiceModule}
        />
        <StatusIndicator
          label="LLM Module"
          status={llmModule}
        />
        <StatusIndicator
          label="FastAPI Server"
          status={fastapiServer}
        />
        <StatusIndicator
          label="Node Controller"
          status={nodeController}
        />
      </div>
    </div>
  );
}
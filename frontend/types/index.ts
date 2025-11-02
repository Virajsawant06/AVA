export interface CommandEntry {
  id: string;
  timestamp: Date;
  command: string;
  status: 'listening' | 'processing' | 'executing' | 'completed' | 'error';
  response?: string;
  executionTime?: number;
}

export interface SystemStatus {
  voiceModule: 'active' | 'inactive' | 'error' | 'loading';
  llmModule: 'active' | 'inactive' | 'error' | 'loading';
  fastapiServer: 'active' | 'inactive' | 'error' | 'loading';
  nodeController: 'active' | 'inactive' | 'error' | 'loading';
}

export interface LogEntry {
  id: string;
  timestamp: Date;
  level: 'info' | 'warn' | 'error' | 'debug';
  component: string;
  message: string;
}

export interface WebSocketMessage {
  type: 'system_status' | 'command_update' | 'log_entry' | 'error';
  data: any;
  timestamp: string;
}

export type ComponentStatus = 'active' | 'inactive' | 'error' | 'loading';
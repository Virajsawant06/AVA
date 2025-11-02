'use client';

import { useState, useEffect } from 'react';
import MicrophoneButton from '../components/MicrophoneButton';
import SystemStatus from '../components/SystemStatus';
import CommandHistory from '../components/CommandHistory';
import LogStream from '../components/LogStream';
import ConnectionStatus from '../components/ConnectionStatus';
import { useWebSocket } from '../hooks/useWebSocket';
import { CommandEntry, SystemStatus as SystemStatusType, LogEntry, WebSocketMessage } from '../types';

export default function Home() {
  const [isRecording, setIsRecording] = useState(false);
  const [systemStatus, setSystemStatus] = useState<SystemStatusType>({
    voiceModule: 'loading',
    llmModule: 'loading',
    fastapiServer: 'loading',
    nodeController: 'active',
  });
  const [commands, setCommands] = useState<CommandEntry[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);

  // WebSocket connection for real-time updates
  const { isConnected, connectionStatus, lastMessage, sendMessage, reconnect } = useWebSocket(
    process.env.NODE_ENV === 'production' 
      ? 'ws://localhost:3001/ws' 
      : 'ws://localhost:3001/ws'
  );

  // Handle WebSocket messages for real-time updates
  useEffect(() => {
    if (lastMessage) {
      handleWebSocketMessage(lastMessage);
    }
  }, [lastMessage]);

  // Simulate system initialization (fallback when WebSocket is not connected)
  useEffect(() => {
    if (!isConnected) {
      const initializeSystem = async () => {
        // Add initial log entry
        const initialLog: LogEntry = {
          id: Date.now().toString(),
          timestamp: new Date(),
          level: 'info',
          component: 'System',
          message: 'Starting AVA Voice Assistant...'
        };
        setLogs(prev => [...prev, initialLog]);

        // Simulate FastAPI server startup
        setTimeout(() => {
          setSystemStatus(prev => ({ ...prev, fastapiServer: 'active' }));
          const log: LogEntry = {
            id: Date.now().toString(),
            timestamp: new Date(),
            level: 'info',
            component: 'FastAPI',
            message: 'FastAPI server started successfully'
          };
          setLogs(prev => [...prev, log]);
        }, 1000);

        // Simulate voice module initialization
        setTimeout(() => {
          setSystemStatus(prev => ({ ...prev, voiceModule: 'active' }));
          const log: LogEntry = {
            id: Date.now().toString(),
            timestamp: new Date(),
            level: 'info',
            component: 'Voice',
            message: 'Voice module initialized with Whisper Tiny'
          };
          setLogs(prev => [...prev, log]);
        }, 1500);

        // Simulate LLM module initialization
        setTimeout(() => {
          setSystemStatus(prev => ({ ...prev, llmModule: 'active' }));
          const log: LogEntry = {
            id: Date.now().toString(),
            timestamp: new Date(),
            level: 'info',
            component: 'LLM',
            message: 'Llama-3.2-1B-Instruct model loaded successfully'
          };
          setLogs(prev => [...prev, log]);
        }, 2000);
      };

      initializeSystem();
    }
  }, [isConnected]);

  const handleWebSocketMessage = (message: WebSocketMessage) => {
    switch (message.type) {
      case 'system_status':
        setSystemStatus(message.data);
        break;
      case 'command_update':
        setCommands(prev => {
          const existingIndex = prev.findIndex(cmd => cmd.id === message.data.id);
          if (existingIndex >= 0) {
            const updated = [...prev];
            updated[existingIndex] = { ...message.data, timestamp: new Date(message.data.timestamp) };
            return updated;
          } else {
            return [...prev, { ...message.data, timestamp: new Date(message.data.timestamp) }];
          }
        });
        break;
      case 'log_entry':
        setLogs(prev => [...prev, { ...message.data, timestamp: new Date(message.data.timestamp) }]);
        break;
      case 'error':
        const errorLog: LogEntry = {
          id: Date.now().toString(),
          timestamp: new Date(),
          level: 'error',
          component: 'System',
          message: message.data?.message || message.data || 'Unknown error occurred'
        };
        setLogs(prev => [...prev, errorLog]);
        break;
    }
  };

  const handleToggleRecording = () => {
    if (isRecording) {
      // Stop recording
      setIsRecording(false);

      // Send stop recording message via WebSocket if connected
      if (isConnected) {
        sendMessage({ type: 'stop_recording' });
      } else {
        // Fallback: Add a sample command to history
        const newCommand: CommandEntry = {
          id: Date.now().toString(),
          timestamp: new Date(),
          command: 'Sample voice command',
          status: 'completed',
          response: 'Command executed successfully',
          executionTime: 1250,
        };

        setCommands(prev => [...prev, newCommand]);

        // Add log entry
        const log: LogEntry = {
          id: Date.now().toString(),
          timestamp: new Date(),
          level: 'info',
          component: 'Voice',
          message: 'Voice command processed: Sample voice command'
        };
        setLogs(prev => [...prev, log]);
      }
    } else {
      // Start recording
      setIsRecording(true);

      // Send start recording message via WebSocket if connected
      if (isConnected) {
        sendMessage({ type: 'start_recording' });
      } else {
        // Fallback: Add listening entry
        const listeningEntry: CommandEntry = {
          id: Date.now().toString(),
          timestamp: new Date(),
          command: '',
          status: 'listening',
        };

        setCommands(prev => [...prev, listeningEntry]);

        // Add log entry
        const log: LogEntry = {
          id: Date.now().toString(),
          timestamp: new Date(),
          level: 'info',
          component: 'Voice',
          message: 'Started listening for voice commands'
        };
        setLogs(prev => [...prev, log]);
      }
    }
  };

  const allSystemsReady = Object.values(systemStatus).every(status => status === 'active');

  return (
    <main className="min-h-screen bg-ava-light">
      <div className="container mx-auto px-4 py-6 max-w-7xl">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl md:text-4xl font-bold text-ava-dark mb-2">
            AVA Voice Assistant
          </h1>
          <p className="text-ava-dark/70 text-sm md:text-base">
            Local AI-powered voice control for your computer
          </p>
        </div>

        {/* Connection Status */}
        <div className="mb-6">
          <ConnectionStatus 
            status={connectionStatus} 
            onReconnect={reconnect}
          />
        </div>

        {/* Main content grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-4 gap-6">
          {/* Left column - System Status */}
          <div className="lg:col-span-1 xl:col-span-1">
            <SystemStatus
              voiceModule={systemStatus.voiceModule}
              llmModule={systemStatus.llmModule}
              fastapiServer={systemStatus.fastapiServer}
              nodeController={systemStatus.nodeController}
            />
          </div>

          {/* Center column - Microphone */}
          <div className="lg:col-span-1 xl:col-span-1 flex flex-col items-center justify-start">
            <div className="bg-white rounded-lg border border-gray-200 p-6 sm:p-8 w-full max-w-sm">
              <div className="text-center mb-6">
                <h2 className="text-lg font-semibold text-ava-dark mb-2">
                  Voice Control
                </h2>
                <p className="text-sm text-gray-600">
                  {allSystemsReady
                    ? 'Ready to listen'
                    : 'Initializing system...'
                  }
                </p>
              </div>

              <div className="flex justify-center">
                <MicrophoneButton
                  isRecording={isRecording}
                  onToggleRecording={handleToggleRecording}
                  disabled={!allSystemsReady}
                />
              </div>
            </div>
          </div>

          {/* Right columns - Command History and Logs */}
          <div className="lg:col-span-2 xl:col-span-2 space-y-6">
            <CommandHistory commands={commands} />
            <LogStream logs={logs} />
          </div>
        </div>

        {/* Footer */}
        <div className="mt-8 text-center text-xs text-gray-500">
          <p>AVA runs locally on your machine - no internet required</p>
        </div>
      </div>
    </main>
  );
}
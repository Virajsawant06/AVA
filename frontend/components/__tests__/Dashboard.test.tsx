/**
 * @jest-environment jsdom
 */

import { render, screen } from '@testing-library/react';
import LogStream from '../LogStream';
import ConnectionStatus from '../ConnectionStatus';
import { LogEntry } from '../../types';

describe('Dashboard Components', () => {
  describe('LogStream', () => {
    const mockLogs: LogEntry[] = [
      {
        id: '1',
        timestamp: new Date('2023-01-01T10:00:00Z'),
        level: 'info',
        component: 'System',
        message: 'System started'
      },
      {
        id: '2',
        timestamp: new Date('2023-01-01T10:01:00Z'),
        level: 'error',
        component: 'Voice',
        message: 'Microphone access denied'
      }
    ];

    it('should render log entries correctly', () => {
      render(<LogStream logs={mockLogs} />);

      expect(screen.getByText('System Logs')).toBeInTheDocument();
      expect(screen.getByText('System started')).toBeInTheDocument();
      expect(screen.getByText('Microphone access denied')).toBeInTheDocument();
      expect(screen.getByText('[System]')).toBeInTheDocument();
      expect(screen.getByText('[Voice]')).toBeInTheDocument();
    });

    it('should show empty state when no logs', () => {
      render(<LogStream logs={[]} />);

      expect(screen.getByText('No logs yet. System logs will appear here in real-time.')).toBeInTheDocument();
    });

    it('should display auto-scroll toggle', () => {
      render(<LogStream logs={mockLogs} />);

      expect(screen.getByText(/Auto-scroll/)).toBeInTheDocument();
      expect(screen.getByText('2 entries')).toBeInTheDocument();
    });
  });

  describe('ConnectionStatus', () => {
    it('should render connected status correctly', () => {
      render(<ConnectionStatus status="connected" />);

      expect(screen.getByText('Connected')).toBeInTheDocument();
      expect(screen.getByText('Real-time updates active')).toBeInTheDocument();
    });

    it('should render error status with reconnect button', () => {
      const mockReconnect = jest.fn();
      render(<ConnectionStatus status="error" onReconnect={mockReconnect} />);

      expect(screen.getByText('Connection Error')).toBeInTheDocument();
      expect(screen.getByText('Failed to connect')).toBeInTheDocument();
      expect(screen.getByText('Reconnect')).toBeInTheDocument();
    });

    it('should render connecting status', () => {
      render(<ConnectionStatus status="connecting" />);

      expect(screen.getByText('Connecting...')).toBeInTheDocument();
      expect(screen.getByText('Establishing connection')).toBeInTheDocument();
    });
  });
});
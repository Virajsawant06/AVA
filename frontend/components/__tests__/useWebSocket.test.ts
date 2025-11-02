/**
 * @jest-environment jsdom
 */

import { renderHook, act } from '@testing-library/react';
import { useWebSocket } from '../../hooks/useWebSocket';

// Mock WebSocket
class MockWebSocket {
  static CONNECTING = 0;
  static OPEN = 1;
  static CLOSING = 2;
  static CLOSED = 3;
  static instances: MockWebSocket[] = [];

  readyState = MockWebSocket.CONNECTING;
  onopen: ((event: Event) => void) | null = null;
  onclose: ((event: CloseEvent) => void) | null = null;
  onmessage: ((event: MessageEvent) => void) | null = null;
  onerror: ((event: Event) => void) | null = null;

  constructor(public url: string) {
    MockWebSocket.instances.push(this);
    
    // Simulate connection opening
    setTimeout(() => {
      this.readyState = MockWebSocket.OPEN;
      if (this.onopen) {
        this.onopen(new Event('open'));
      }
    }, 10);
  }

  send(data: string) {
    // Mock send functionality
  }

  close(code?: number, reason?: string) {
    this.readyState = MockWebSocket.CLOSED;
    if (this.onclose) {
      this.onclose(new CloseEvent('close', { code: code || 1000, reason }));
    }
  }
}

// Replace global WebSocket with mock
(global as any).WebSocket = MockWebSocket;

describe('useWebSocket', () => {
  beforeEach(() => {
    jest.clearAllTimers();
    jest.useFakeTimers();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it('should initialize with disconnected state', () => {
    const { result } = renderHook(() => useWebSocket('ws://localhost:3001/ws'));

    expect(result.current.isConnected).toBe(false);
    expect(result.current.connectionStatus).toBe('connecting');
    expect(result.current.lastMessage).toBe(null);
  });

  it('should connect and update status', async () => {
    const { result } = renderHook(() => useWebSocket('ws://localhost:3001/ws'));

    // Fast-forward timers to trigger connection
    act(() => {
      jest.advanceTimersByTime(20);
    });

    expect(result.current.isConnected).toBe(true);
    expect(result.current.connectionStatus).toBe('connected');
  });

  it('should handle incoming messages', async () => {
    const { result } = renderHook(() => useWebSocket('ws://localhost:3001/ws'));

    // Wait for connection
    act(() => {
      jest.advanceTimersByTime(20);
    });

    // Simulate incoming message
    const mockMessage = {
      type: 'system_status',
      data: { voiceModule: 'active' },
      timestamp: new Date().toISOString()
    };

    // Get the WebSocket instance and trigger message event
    const wsInstances = (MockWebSocket as any).instances || [];
    const wsInstance = wsInstances[wsInstances.length - 1];
    
    if (wsInstance && wsInstance.onmessage) {
      act(() => {
        wsInstance.onmessage(new MessageEvent('message', {
          data: JSON.stringify(mockMessage)
        }));
      });
    }

    expect(result.current.lastMessage).toEqual(mockMessage);
  });
});
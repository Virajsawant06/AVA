'use client';

import { useState } from 'react';

interface MicrophoneButtonProps {
  isRecording: boolean;
  onToggleRecording: () => void;
  disabled?: boolean;
}

export default function MicrophoneButton({ 
  isRecording, 
  onToggleRecording, 
  disabled = false 
}: MicrophoneButtonProps) {
  const [isPressed, setIsPressed] = useState(false);

  return (
    <div className="flex flex-col items-center space-y-4">
      <button
        onClick={onToggleRecording}
        disabled={disabled}
        onMouseDown={() => setIsPressed(true)}
        onMouseUp={() => setIsPressed(false)}
        onMouseLeave={() => setIsPressed(false)}
        className={`
          mic-button
          relative w-20 h-20 rounded-full
          flex items-center justify-center
          border-4 transition-all duration-200 ease-in-out
          ${isRecording 
            ? 'bg-red-500 border-red-600 recording' 
            : 'bg-ava-primary border-ava-primary hover:bg-blue-600 hover:border-blue-600'
          }
          ${disabled 
            ? 'opacity-50 cursor-not-allowed' 
            : 'cursor-pointer hover:shadow-lg active:scale-95'
          }
          ${isPressed ? 'scale-95' : ''}
        `}
      >
        {/* Microphone Icon */}
        <svg
          width="32"
          height="32"
          viewBox="0 0 24 24"
          fill="none"
          className="text-white"
        >
          <path
            d="M12 1C10.34 1 9 2.34 9 4V12C9 13.66 10.34 15 12 15C13.66 15 15 13.66 15 12V4C15 2.34 13.66 1 12 1Z"
            fill="currentColor"
          />
          <path
            d="M19 10V12C19 16.42 15.42 20 11 20H13C17.42 20 21 16.42 21 12V10H19Z"
            fill="currentColor"
          />
          <path
            d="M5 10V12C5 16.42 8.58 20 13 20H11C6.58 20 3 16.42 3 12V10H5Z"
            fill="currentColor"
          />
          <path
            d="M11 22H13V24H11V22Z"
            fill="currentColor"
          />
        </svg>

        {/* Recording indicator ring */}
        {isRecording && (
          <div className="absolute inset-0 rounded-full border-4 border-red-300 recording-ring" />
        )}
      </button>

      {/* Status text */}
      <div className="text-center">
        <p className={`text-sm font-medium transition-colors duration-200 ${
          isRecording ? 'text-red-600' : 'text-ava-dark'
        }`}>
          {isRecording ? 'Recording...' : disabled ? 'Disabled' : 'Click to speak'}
        </p>
      </div>
    </div>
  );
}
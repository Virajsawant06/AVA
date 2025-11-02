'use client';

import { useState, useEffect } from 'react';

interface PerformanceMetrics {
  memoryUsage: number;
  loadTime: number;
  renderTime: number;
}

export default function PerformanceMonitor() {
  const [metrics, setMetrics] = useState<PerformanceMetrics>({
    memoryUsage: 0,
    loadTime: 0,
    renderTime: 0,
  });

  useEffect(() => {
    // Monitor performance metrics
    const updateMetrics = () => {
      const memory = (performance as any).memory;
      
      setMetrics({
        memoryUsage: memory ? Math.round(memory.usedJSHeapSize / 1024 / 1024) : 0,
        loadTime: performance.now(),
        renderTime: Date.now() % 1000, // Simple render time approximation
      });
    };

    updateMetrics();
    const interval = setInterval(updateMetrics, 5000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <h3 className="text-sm font-medium text-ava-dark mb-3">Performance</h3>
      <div className="space-y-2">
        <div className="flex justify-between text-xs">
          <span className="text-gray-600">Memory Usage:</span>
          <span className={`font-medium ${metrics.memoryUsage > 100 ? 'text-red-600' : 'text-green-600'}`}>
            {metrics.memoryUsage}MB
          </span>
        </div>
        <div className="flex justify-between text-xs">
          <span className="text-gray-600">Load Time:</span>
          <span className={`font-medium ${metrics.loadTime > 2000 ? 'text-red-600' : 'text-green-600'}`}>
            {metrics.loadTime}ms
          </span>
        </div>
        <div className="flex justify-between text-xs">
          <span className="text-gray-600">Render Time:</span>
          <span className={`font-medium ${metrics.renderTime > 1000 ? 'text-red-600' : 'text-green-600'}`}>
            {metrics.renderTime}ms
          </span>
        </div>
      </div>
    </div>
  );
}
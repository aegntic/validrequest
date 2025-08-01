import React, { ReactElement } from 'react';
import { render, RenderOptions } from '@testing-library/react';
import { SearchResult } from '../../types';

// Custom render function that includes providers if needed
const customRender = (
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>
) => render(ui, { ...options });

export * from '@testing-library/react';
export { customRender as render };

// Mock data factories
export const createMockSearchResult = (overrides?: Partial<SearchResult>): SearchResult => ({
  search_id: 'mock_search_123',
  query: 'test@example.com',
  status: 'completed',
  search_time: 1.5,
  cached: false,
  data: {
    query: 'test@example.com',
    query_type: 'email',
    confidence_score: 0.8,
    timestamp: '2024-01-01T00:00:00Z',
    results: [
      {
        source: 'theharvester',
        emails: ['test@example.com'],
        profiles: [],
        hosts: ['example.com']
      }
    ],
    summary: {
      total_emails: 1,
      total_profiles: 0,
      total_hosts: 1,
      sources_used: ['theharvester']
    }
  },
  ...overrides,
});

export const createMockOsintResult = (overrides?: any) => ({
  source: 'theharvester',
  emails: ['test@example.com'],
  profiles: [],
  hosts: ['example.com'],
  ...overrides,
});

// Mock API responses
export const mockApiResponses = {
  searchSuccess: {
    search_id: 'success_123',
    query: 'test@example.com',
    status: 'processing',
    message: 'Search initiated'
  },
  
  searchResults: {
    search_id: 'success_123',
    query: 'test@example.com',
    query_type: 'email',
    status: 'completed',
    confidence_score: 0.85,
    timestamp: '2024-01-01T00:00:00Z',
    results: [
      {
        source: 'theharvester',
        emails: ['test@example.com', 'test2@example.com'],
        profiles: [],
        hosts: ['example.com']
      }
    ],
    summary: {
      total_emails: 2,
      total_profiles: 0,
      total_hosts: 1,
      sources_used: ['theharvester']
    }
  },
  
  searchError: {
    error: 'Search failed',
    detail: 'Unable to process search request'
  },
  
  exportResponse: {
    format: 'json',
    data: [
      {
        search_id: 'export_123',
        query: 'test@example.com',
        results: []
      }
    ],
    filename: 'export_test.json'
  }
};

// Helper function to create mock fetch responses
export const createMockFetch = (response: any, ok: boolean = true) => {
  return jest.fn().mockResolvedValue({
    ok,
    status: ok ? 200 : 400,
    json: jest.fn().mockResolvedValue(response),
    text: jest.fn().mockResolvedValue(JSON.stringify(response)),
  });
};

// WebSocket mock helpers
export const createMockWebSocket = () => {
  const mockWS = {
    send: jest.fn(),
    close: jest.fn(),
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    readyState: WebSocket.OPEN,
  };
  
  return mockWS;
};

// Local storage mock
export const mockLocalStorage = (() => {
  let store: Record<string, string> = {};
  
  return {
    getItem: jest.fn((key: string) => store[key] || null),
    setItem: jest.fn((key: string, value: string) => {
      store[key] = value;
    }),
    removeItem: jest.fn((key: string) => {
      delete store[key];
    }),
    clear: jest.fn(() => {
      store = {};
    }),
    length: 0,
    key: jest.fn(),
  };
})();

// Common test assertions
export const expectElementToBeVisible = (element: HTMLElement) => {
  expect(element).toBeInTheDocument();
  expect(element).toBeVisible();
};

export const expectElementToHaveLoadingState = (element: HTMLElement) => {
  expect(element).toBeDisabled();
  expect(element).toHaveTextContent(/loading|searching|processing/i);
};

// Async utilities
export const waitForApiCall = async (mockFn: jest.Mock, timeout = 5000) => {
  const startTime = Date.now();
  while (Date.now() - startTime < timeout) {
    if (mockFn.mock.calls.length > 0) {
      return;
    }
    await new Promise(resolve => setTimeout(resolve, 10));
  }
  throw new Error('API call was not made within timeout period');
};

// Form testing helpers
export const fillSearchForm = async (
  user: any,
  query: string,
  deepSearch: boolean = false
) => {
  const input = document.querySelector('input[placeholder*="Enter name, email"]') as HTMLInputElement;
  const checkbox = document.querySelector('input[type="checkbox"]') as HTMLInputElement;
  
  if (input) {
    await user.clear(input);
    await user.type(input, query);
  }
  
  if (deepSearch && checkbox && !checkbox.checked) {
    await user.click(checkbox);
  } else if (!deepSearch && checkbox && checkbox.checked) {
    await user.click(checkbox);
  }
};

export const submitSearchForm = async (user: any) => {
  const submitButton = document.querySelector('button[type="submit"]') as HTMLButtonElement;
  if (submitButton) {
    await user.click(submitButton);
  }
};

// Error simulation helpers
export const simulateNetworkError = () => {
  return Promise.reject(new Error('Network Error'));
};

export const simulateApiError = (status: number, message: string) => {
  const error = new Error(message) as any;
  error.status = status;
  error.response = {
    status,
    data: { detail: message }
  };
  return Promise.reject(error);
};

// Performance testing helpers
export const measureRenderTime = (renderFn: () => void) => {
  const start = performance.now();
  renderFn();
  const end = performance.now();
  return end - start;
};

export const expectRenderTimeToBeUnder = (renderFn: () => void, maxTime: number) => {
  const renderTime = measureRenderTime(renderFn);
  expect(renderTime).toBeLessThan(maxTime);
};
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';

import App from '../../App';
import * as apiService from '../../services/api';
import { mockApiResponses, createMockFetch } from '../utils/test-utils';

// Mock the API service
jest.mock('../../services/api');
const mockSearchContact = apiService.searchContact as jest.MockedFunction<typeof apiService.searchContact>;
const mockGetSearchResults = apiService.getSearchResults as jest.MockedFunction<typeof apiService.getSearchResults>;
const mockExportSearchResults = apiService.exportSearchResults as jest.MockedFunction<typeof apiService.exportSearchResults>;

// Mock WebSocket
const mockWebSocket = {
  send: jest.fn(),
  close: jest.fn(),
  addEventListener: jest.fn(),
  removeEventListener: jest.fn(),
  readyState: WebSocket.OPEN,
};

// Mock the WebSocket constructor
global.WebSocket = jest.fn().mockImplementation(() => mockWebSocket);

describe('Search Flow Integration Tests', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    
    // Reset WebSocket mock
    (mockWebSocket.addEventListener as jest.Mock).mockClear();
    (mockWebSocket.send as jest.Mock).mockClear();
    
    // Mock localStorage
    const localStorageMock = {
      getItem: jest.fn(),
      setItem: jest.fn(),
      removeItem: jest.fn(),
      clear: jest.fn(),
    };
    Object.defineProperty(window, 'localStorage', {
      value: localStorageMock,
      writable: true,
    });
  });

  it('completes full search flow from input to results', async () => {
    const user = userEvent.setup();
    
    // Mock API responses
    mockSearchContact.mockResolvedValue(mockApiResponses.searchSuccess);
    mockGetSearchResults.mockResolvedValue(mockApiResponses.searchResults);
    
    render(<App />);
    
    // 1. User enters search query
    const searchInput = screen.getByPlaceholderText(/enter name, email, phone/i);
    await user.type(searchInput, 'john.doe@example.com');
    
    // 2. User submits search
    const searchButton = screen.getByRole('button', { name: /search/i });
    await user.click(searchButton);
    
    // 3. Verify API call was made
    expect(mockSearchContact).toHaveBeenCalledWith({
      query: 'john.doe@example.com',
      sources: ['theharvester', 'sherlock'],
      deepSearch: false
    });
    
    // 4. Wait for results to appear
    await waitFor(() => {
      expect(screen.getByText(/results for:/i)).toBeInTheDocument();
    });
    
    // 5. Verify results are displayed
    expect(screen.getByText('john.doe@example.com')).toBeInTheDocument();
    expect(screen.getByText(/confidence: 85%/i)).toBeInTheDocument();
  });

  it('handles search with deep search enabled', async () => {
    const user = userEvent.setup();
    
    mockSearchContact.mockResolvedValue(mockApiResponses.searchSuccess);
    mockGetSearchResults.mockResolvedValue(mockApiResponses.searchResults);
    
    render(<App />);
    
    const searchInput = screen.getByPlaceholderText(/enter name, email, phone/i);
    const deepSearchCheckbox = screen.getByLabelText(/enable deep search/i);
    const searchButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(searchInput, 'test@example.com');
    await user.click(deepSearchCheckbox);
    await user.click(searchButton);
    
    expect(mockSearchContact).toHaveBeenCalledWith({
      query: 'test@example.com',
      sources: ['theharvester', 'sherlock'],
      deepSearch: true
    });
  });

  it('displays loading state during search', async () => {
    const user = userEvent.setup();
    
    // Create a promise that we can control
    let resolveSearch: (value: any) => void;
    const searchPromise = new Promise(resolve => {
      resolveSearch = resolve;
    });
    mockSearchContact.mockReturnValue(searchPromise);
    
    render(<App />);
    
    const searchInput = screen.getByPlaceholderText(/enter name, email, phone/i);
    const searchButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(searchInput, 'test@example.com');
    await user.click(searchButton);
    
    // Verify loading state
    expect(screen.getByText(/searching/i)).toBeInTheDocument();
    expect(searchButton).toBeDisabled();
    expect(searchInput).toBeDisabled();
    
    // Resolve the search
    resolveSearch!(mockApiResponses.searchSuccess);
    
    await waitFor(() => {
      expect(screen.queryByText(/searching/i)).not.toBeInTheDocument();
    });
  });

  it('handles search errors gracefully', async () => {
    const user = userEvent.setup();
    
    mockSearchContact.mockRejectedValue(new Error('Network error'));
    
    render(<App />);
    
    const searchInput = screen.getByPlaceholderText(/enter name, email, phone/i);
    const searchButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(searchInput, 'test@example.com');
    await user.click(searchButton);
    
    await waitFor(() => {
      expect(screen.getByText(/error occurred/i)).toBeInTheDocument();
    });
  });

  it('switches between table and JSON view modes', async () => {
    const user = userEvent.setup();
    
    mockSearchContact.mockResolvedValue(mockApiResponses.searchSuccess);
    mockGetSearchResults.mockResolvedValue(mockApiResponses.searchResults);
    
    render(<App />);
    
    // Perform search first
    const searchInput = screen.getByPlaceholderText(/enter name, email, phone/i);
    const searchButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(searchInput, 'test@example.com');
    await user.click(searchButton);
    
    await waitFor(() => {
      expect(screen.getByText(/results for:/i)).toBeInTheDocument();
    });
    
    // Should start in table view
    expect(screen.getByTestId('results-table')).toBeInTheDocument();
    
    // Switch to JSON view
    const jsonButton = screen.getByRole('button', { name: /json/i });
    await user.click(jsonButton);
    
    expect(screen.getByTestId('results-json')).toBeInTheDocument();
    expect(screen.queryByTestId('results-table')).not.toBeInTheDocument();
    
    // Switch back to table view
    const tableButton = screen.getByRole('button', { name: /table/i });
    await user.click(tableButton);
    
    expect(screen.getByTestId('results-table')).toBeInTheDocument();
    expect(screen.queryByTestId('results-json')).not.toBeInTheDocument();
  });

  it('exports search results', async () => {
    const user = userEvent.setup();
    
    mockSearchContact.mockResolvedValue(mockApiResponses.searchSuccess);
    mockGetSearchResults.mockResolvedValue(mockApiResponses.searchResults);
    mockExportSearchResults.mockResolvedValue(mockApiResponses.exportResponse);
    
    // Mock document.createElement for download
    const mockLink = {
      setAttribute: jest.fn(),
      click: jest.fn(),
    };
    jest.spyOn(document, 'createElement').mockReturnValue(mockLink as any);
    
    render(<App />);
    
    // Perform search
    const searchInput = screen.getByPlaceholderText(/enter name, email, phone/i);
    const searchButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(searchInput, 'test@example.com');
    await user.click(searchButton);
    
    await waitFor(() => {
      expect(screen.getByText(/results for:/i)).toBeInTheDocument();
    });
    
    // Export results
    const exportButton = screen.getByRole('button', { name: /export/i });
    await user.click(exportButton);
    
    await waitFor(() => {
      expect(mockExportSearchResults).toHaveBeenCalled();
    });
    
    expect(document.createElement).toHaveBeenCalledWith('a');
  });

  it('handles WebSocket real-time updates', async () => {
    const user = userEvent.setup();
    
    mockSearchContact.mockResolvedValue(mockApiResponses.searchSuccess);
    
    render(<App />);
    
    // Perform search
    const searchInput = screen.getByPlaceholderText(/enter name, email, phone/i);
    const searchButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(searchInput, 'test@example.com');
    await user.click(searchButton);
    
    // Verify WebSocket connection was established
    expect(WebSocket).toHaveBeenCalled();
    expect(mockWebSocket.addEventListener).toHaveBeenCalledWith('message', expect.any(Function));
    
    // Simulate WebSocket message
    const messageHandler = (mockWebSocket.addEventListener as jest.Mock).mock.calls
      .find(call => call[0] === 'message')?.[1];
    
    if (messageHandler) {
      const mockEvent = {
        data: JSON.stringify({
          type: 'search_update',
          search_id: 'success_123',
          status: 'completed',
          data: mockApiResponses.searchResults
        })
      };
      
      messageHandler(mockEvent);
      
      await waitFor(() => {
        expect(screen.getByText(/results for:/i)).toBeInTheDocument();
      });
    }
  });

  it('handles multiple searches and maintains history', async () => {
    const user = userEvent.setup();
    
    mockSearchContact
      .mockResolvedValueOnce({ ...mockApiResponses.searchSuccess, search_id: 'search_1' })
      .mockResolvedValueOnce({ ...mockApiResponses.searchSuccess, search_id: 'search_2' });
    
    mockGetSearchResults
      .mockResolvedValueOnce({ ...mockApiResponses.searchResults, search_id: 'search_1', query: 'first@example.com' })
      .mockResolvedValueOnce({ ...mockApiResponses.searchResults, search_id: 'search_2', query: 'second@example.com' });
    
    render(<App />);
    
    const searchInput = screen.getByPlaceholderText(/enter name, email, phone/i);
    const searchButton = screen.getByRole('button', { name: /search/i });
    
    // First search
    await user.type(searchInput, 'first@example.com');
    await user.click(searchButton);
    
    await waitFor(() => {
      expect(screen.getByText('first@example.com')).toBeInTheDocument();
    });
    
    // Second search
    await user.clear(searchInput);
    await user.type(searchInput, 'second@example.com');
    await user.click(searchButton);
    
    await waitFor(() => {
      expect(screen.getByText('second@example.com')).toBeInTheDocument();
    });
    
    // Verify both searches were made
    expect(mockSearchContact).toHaveBeenCalledTimes(2);
  });
});
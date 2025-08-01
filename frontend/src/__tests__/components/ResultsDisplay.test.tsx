import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';

import ResultsDisplay from '../../components/ResultsDisplay';
import { SearchResult } from '../../types';
import * as apiService from '../../services/api';

// Mock the child components
jest.mock('../../components/ResultsTable', () => {
  return function MockResultsTable({ data }: any) {
    return <div data-testid="results-table">Results Table with {data.summary?.total_emails || 0} emails</div>;
  };
});

jest.mock('../../components/ResultsJson', () => {
  return function MockResultsJson({ data }: any) {
    return <div data-testid="results-json">Results JSON with {data.summary?.total_emails || 0} emails</div>;
  };
});

// Mock the API service
jest.mock('../../services/api');
const mockExportSearchResults = apiService.exportSearchResults as jest.MockedFunction<typeof apiService.exportSearchResults>;

describe('ResultsDisplay', () => {
  const mockOnViewModeChange = jest.fn();

  const sampleResults: SearchResult = {
    search_id: 'test_search_123',
    query: 'john.doe@example.com',
    status: 'completed',
    search_time: 2.5,
    cached: false,
    data: {
      query: 'john.doe@example.com',
      query_type: 'email',
      confidence_score: 0.85,
      timestamp: '2024-01-01T00:00:00Z',
      results: [
        {
          source: 'theharvester',
          emails: ['john.doe@example.com', 'jdoe@example.com'],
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
    }
  };

  const defaultProps = {
    results: sampleResults,
    viewMode: 'table' as const,
    onViewModeChange: mockOnViewModeChange,
  };

  beforeEach(() => {
    jest.clearAllMocks();
    
    // Mock successful export by default
    mockExportSearchResults.mockResolvedValue({
      data: sampleResults.data,
      filename: 'export_test.json'
    });
    
    // Mock document.createElement for download
    const mockLink = {
      setAttribute: jest.fn(),
      click: jest.fn(),
    };
    jest.spyOn(document, 'createElement').mockReturnValue(mockLink as any);
  });

  afterEach(() => {
    jest.restoreAllMocks();
  });

  it('renders results display with query information', () => {
    render(<ResultsDisplay {...defaultProps} />);
    
    expect(screen.getByText(/results for:/i)).toBeInTheDocument();
    expect(screen.getByText('john.doe@example.com')).toBeInTheDocument();
  });

  it('shows table view by default', () => {
    render(<ResultsDisplay {...defaultProps} />);
    
    expect(screen.getByTestId('results-table')).toBeInTheDocument();
    expect(screen.queryByTestId('results-json')).not.toBeInTheDocument();
  });

  it('switches to JSON view when JSON button is clicked', async () => {
    const user = userEvent.setup();
    render(<ResultsDisplay {...defaultProps} />);
    
    const jsonButton = screen.getByRole('button', { name: /json/i });
    await user.click(jsonButton);
    
    expect(mockOnViewModeChange).toHaveBeenCalledWith('json');
  });

  it('switches to table view when table button is clicked', async () => {
    const user = userEvent.setup();
    render(<ResultsDisplay {...defaultProps} viewMode="json" />);
    
    const tableButton = screen.getByRole('button', { name: /table/i });
    await user.click(tableButton);
    
    expect(mockOnViewModeChange).toHaveBeenCalledWith('table');
  });

  it('shows JSON view when viewMode is json', () => {
    render(<ResultsDisplay {...defaultProps} viewMode="json" />);
    
    expect(screen.getByTestId('results-json')).toBeInTheDocument();
    expect(screen.queryByTestId('results-table')).not.toBeInTheDocument();
  });

  it('displays search metadata correctly', () => {
    render(<ResultsDisplay {...defaultProps} />);
    
    expect(screen.getByText(/status: completed/i)).toBeInTheDocument();
    expect(screen.getByText(/search time: 2.50s/i)).toBeInTheDocument();
    expect(screen.getByText(/fresh search/i)).toBeInTheDocument();
    expect(screen.getByText(/confidence: 85%/i)).toBeInTheDocument();
  });

  it('shows cached indicator when results are cached', () => {
    const cachedResults = { ...sampleResults, cached: true };
    render(<ResultsDisplay {...defaultProps} results={cachedResults} />);
    
    expect(screen.getByText(/cached result/i)).toBeInTheDocument();
  });

  it('shows processing state correctly', () => {
    const processingResults = { ...sampleResults, status: 'processing' as const, data: undefined };
    render(<ResultsDisplay {...defaultProps} results={processingResults} />);
    
    expect(screen.getByText(/processing your search/i)).toBeInTheDocument();
    expect(screen.getByText(/this may take a few moments/i)).toBeInTheDocument();
    expect(screen.queryByTestId('results-table')).not.toBeInTheDocument();
  });

  it('shows pending state correctly', () => {
    const pendingResults = { ...sampleResults, status: 'pending' as const, data: undefined };
    render(<ResultsDisplay {...defaultProps} results={pendingResults} />);
    
    expect(screen.getByText(/processing your search/i)).toBeInTheDocument();
  });

  it('shows failed state with error message', () => {
    const failedResults = { 
      ...sampleResults, 
      status: 'failed' as const, 
      data: undefined,
      error: 'Network error occurred'
    };
    render(<ResultsDisplay {...defaultProps} results={failedResults} />);
    
    expect(screen.getByText(/search failed/i)).toBeInTheDocument();
    expect(screen.getByText('Network error occurred')).toBeInTheDocument();
  });

  it('shows no results message when data is null', () => {
    const noDataResults = { ...sampleResults, data: null };
    render(<ResultsDisplay {...defaultProps} results={noDataResults} />);
    
    expect(screen.getByText(/no results found/i)).toBeInTheDocument();
  });

  it('handles export functionality', async () => {
    const user = userEvent.setup();
    render(<ResultsDisplay {...defaultProps} />);
    
    const exportButton = screen.getByRole('button', { name: /export/i });
    await user.click(exportButton);
    
    await waitFor(() => {
      expect(mockExportSearchResults).toHaveBeenCalledWith('json', ['test_search_123']);
    });
    
    expect(document.createElement).toHaveBeenCalledWith('a');
  });

  it('handles export error gracefully', async () => {
    const consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation();
    mockExportSearchResults.mockRejectedValue(new Error('Export failed'));
    
    const user = userEvent.setup();
    render(<ResultsDisplay {...defaultProps} />);
    
    const exportButton = screen.getByRole('button', { name: /export/i });
    await user.click(exportButton);
    
    await waitFor(() => {
      expect(consoleErrorSpy).toHaveBeenCalledWith('Export failed:', expect.any(Error));
    });
    
    consoleErrorSpy.mockRestore();
  });

  it('highlights active view mode button', () => {
    render(<ResultsDisplay {...defaultProps} />);
    
    const tableButton = screen.getByRole('button', { name: /table/i });
    const jsonButton = screen.getByRole('button', { name: /json/i });
    
    expect(tableButton).toHaveClass('bg-purple-500');
    expect(jsonButton).not.toHaveClass('bg-purple-500');
  });

  it('does not show search time when not provided', () => {
    const resultsWithoutTime = { ...sampleResults, search_time: undefined };
    render(<ResultsDisplay {...defaultProps} results={resultsWithoutTime} />);
    
    expect(screen.queryByText(/search time:/i)).not.toBeInTheDocument();
  });

  it('does not show confidence score when not provided', () => {
    const resultsWithoutConfidence = {
      ...sampleResults,
      data: { ...sampleResults.data!, confidence_score: undefined }
    };
    render(<ResultsDisplay {...defaultProps} results={resultsWithoutConfidence} />);
    
    expect(screen.queryByText(/confidence:/i)).not.toBeInTheDocument();
  });
});
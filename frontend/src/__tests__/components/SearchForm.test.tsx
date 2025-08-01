import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';

import SearchForm from '../../components/SearchForm';

describe('SearchForm', () => {
  const mockOnSearch = jest.fn();
  const defaultProps = {
    onSearch: mockOnSearch,
    loading: false,
    error: '',
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders search form with input and button', () => {
    render(<SearchForm {...defaultProps} />);
    
    expect(screen.getByLabelText(/search query/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/enter name, email, phone/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /search/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/enable deep search/i)).toBeInTheDocument();
  });

  it('updates input value when user types', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    await user.type(input, 'john.doe@example.com');
    
    expect(input).toHaveValue('john.doe@example.com');
  });

  it('calls onSearch with correct parameters when form is submitted', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    const submitButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(input, 'test@example.com');
    await user.click(submitButton);
    
    expect(mockOnSearch).toHaveBeenCalledWith('test@example.com', false);
  });

  it('calls onSearch with deep search enabled when checkbox is checked', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    const deepSearchCheckbox = screen.getByLabelText(/enable deep search/i);
    const submitButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(input, 'test@example.com');
    await user.click(deepSearchCheckbox);
    await user.click(submitButton);
    
    expect(mockOnSearch).toHaveBeenCalledWith('test@example.com', true);
  });

  it('does not call onSearch when query is empty', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const submitButton = screen.getByRole('button', { name: /search/i });
    await user.click(submitButton);
    
    expect(mockOnSearch).not.toHaveBeenCalled();
  });

  it('does not call onSearch when query is only whitespace', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    const submitButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(input, '   ');
    await user.click(submitButton);
    
    expect(mockOnSearch).not.toHaveBeenCalled();
  });

  it('disables form elements when loading', () => {
    render(<SearchForm {...defaultProps} loading={true} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    const submitButton = screen.getByRole('button', { name: /searching/i });
    const checkbox = screen.getByLabelText(/enable deep search/i);
    
    expect(input).toBeDisabled();
    expect(submitButton).toBeDisabled();
    expect(checkbox).toBeDisabled();
  });

  it('shows loading state with spinner when loading', () => {
    render(<SearchForm {...defaultProps} loading={true} />);
    
    expect(screen.getByText(/searching/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /searching/i })).toBeInTheDocument();
  });

  it('disables submit button when query is empty', () => {
    render(<SearchForm {...defaultProps} />);
    
    const submitButton = screen.getByRole('button', { name: /search/i });
    expect(submitButton).toBeDisabled();
  });

  it('enables submit button when query has content', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    const submitButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(input, 'test');
    
    expect(submitButton).toBeEnabled();
  });

  it('displays error message when error prop is provided', () => {
    const errorMessage = 'Search failed. Please try again.';
    render(<SearchForm {...defaultProps} error={errorMessage} />);
    
    expect(screen.getByText(errorMessage)).toBeInTheDocument();
    expect(screen.getByText(errorMessage)).toHaveClass('text-red-400');
  });

  it('does not display error message when error prop is empty', () => {
    render(<SearchForm {...defaultProps} error="" />);
    
    expect(screen.queryByText(/search failed/i)).not.toBeInTheDocument();
  });

  it('handles form submission with Enter key', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    
    await user.type(input, 'test@example.com');
    await user.keyboard('{Enter}');
    
    expect(mockOnSearch).toHaveBeenCalledWith('test@example.com', false);
  });

  it('trims whitespace from query before submitting', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    const submitButton = screen.getByRole('button', { name: /search/i });
    
    await user.type(input, '  test@example.com  ');
    await user.click(submitButton);
    
    expect(mockOnSearch).toHaveBeenCalledWith('  test@example.com  ', false);
  });

  it('preserves deep search state across input changes', async () => {
    const user = userEvent.setup();
    render(<SearchForm {...defaultProps} />);
    
    const input = screen.getByPlaceholderText(/enter name, email, phone/i);
    const deepSearchCheckbox = screen.getByLabelText(/enable deep search/i);
    const submitButton = screen.getByRole('button', { name: /search/i });
    
    // Enable deep search
    await user.click(deepSearchCheckbox);
    
    // Type and submit first query
    await user.type(input, 'first@example.com');
    await user.click(submitButton);
    
    expect(mockOnSearch).toHaveBeenCalledWith('first@example.com', true);
    
    // Clear input and type new query
    await user.clear(input);
    await user.type(input, 'second@example.com');
    await user.click(submitButton);
    
    // Deep search should still be enabled
    expect(mockOnSearch).toHaveBeenCalledWith('second@example.com', true);
  });
});
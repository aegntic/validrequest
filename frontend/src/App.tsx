import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import SearchForm from './components/SearchForm';
import ResultsDisplay from './components/ResultsDisplay';
import SearchHistory from './components/SearchHistory';
import ErrorBoundary from './components/ErrorBoundary';
import Auth from './components/Auth';
import { SearchResult, SearchHistoryItem } from './types';
import { searchContact, getSearchResults } from './services/api';
import { useWebSocket } from './hooks/useWebSocket';
import { supabase } from './lib/supabase';

function App() {
  const [searchResults, setSearchResults] = useState<SearchResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [searchHistory, setSearchHistory] = useState<SearchHistoryItem[]>([]);
  const [viewMode, setViewMode] = useState<'table' | 'json'>('table');
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState<any>(null);

  // Check for existing Supabase session on mount
  useEffect(() => {
    const initializeAuth = async () => {
      try {
        // First, handle any OAuth callback in the URL
        const { data, error } = await supabase.auth.getSession();
        
        if (error) {
          console.error('Error getting session:', error);
          return;
        }

        if (data.session) {
          setIsAuthenticated(true);
          setUser(data.session.user);
          
          // Clean up any OAuth parameters from URL
          if (window.location.hash || window.location.search.includes('code=')) {
            window.history.replaceState({}, document.title, window.location.pathname);
          }
        } else {
          // Check for legacy token storage (cleanup from old implementation)
          const storedToken = localStorage.getItem('supabase.auth.token');
          if (storedToken) {
            localStorage.removeItem('supabase.auth.token');
          }
        }
      } catch (err) {
        console.error('Auth initialization error:', err);
      }
    };

    initializeAuth();

    // Set up auth state change listener
    const { data: { subscription } } = supabase.auth.onAuthStateChange(async (event, session) => {
      console.log('Auth state change:', event, session);
      
      if (session) {
        setIsAuthenticated(true);
        setUser(session.user);
      } else {
        setIsAuthenticated(false);
        setUser(null);
      }
    });

    return () => subscription.unsubscribe();
  }, []);

  // WebSocket connection for real-time updates
  const { isConnected, lastMessage, subscribeToSearch } = useWebSocket();

  // Handle WebSocket messages
  useEffect(() => {
    if (lastMessage?.type === 'search_update' && lastMessage.search_id && searchResults?.search_id === lastMessage.search_id) {
      if (lastMessage.status === 'completed') {
        // Fetch complete results
        handleSearchComplete(lastMessage.search_id);
      } else if (lastMessage.status === 'failed') {
        setSearchResults(prev => prev ? { ...prev, status: 'failed', error: lastMessage.message } : null);
      }
    }
  }, [lastMessage, searchResults]);  const handleSearchComplete = async (searchId: string) => {
    try {
      const data = await getSearchResults(searchId);
      setSearchResults(data);
      addToHistory(data);
    } catch (err) {
      console.error('Failed to fetch complete results:', err);
    }
  };

  const handleSearch = async (query: string, deepSearch: boolean) => {
    setLoading(true);
    setError('');

    try {
      const result = await searchContact(query, deepSearch);
      setSearchResults(result);
      
      if (result.status === 'pending' || result.status === 'processing') {
        // Subscribe to WebSocket updates for this search
        if (isConnected) {
          subscribeToSearch(result.search_id);
        }
      } else if (result.status === 'completed') {
        addToHistory(result);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to search. Please try again.');
    } finally {
      setLoading(false);
    }
  };  const addToHistory = (result: SearchResult) => {
    if (result.data) {
      setSearchHistory(prev => {
        const newItem: SearchHistoryItem = {
          id: result.search_id,
          query: result.query,
          timestamp: new Date().toISOString(),
          resultCount: result.data ? 1 : 0
        };
        return [newItem, ...prev.slice(0, 9)];
      });
    }
  };

  const handleHistoryClick = (item: SearchHistoryItem) => {
    // Re-run the search
    handleSearch(item.query, false);
  };

  const handleAuthenticated = (token: string, userData: any) => {
    setIsAuthenticated(true);
    setUser(userData);
  };

  const handleLogout = async () => {
    await supabase.auth.signOut();
    setIsAuthenticated(false);
    setUser(null);
    setSearchResults(null);
    setSearchHistory([]);
  };

  if (!isAuthenticated) {
    return (
      <ErrorBoundary>
        <div className="min-h-screen bg-gray-900 text-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="py-12">
              <div className="text-center mb-8">
                <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
                  VALID REQUEST
                </h1>
                <p className="text-gray-400 mt-2">reCONTACT // reCONNECT</p>
                <p className="text-gray-500 mt-1">by ae.ltd</p>
                <p className="text-gray-500 mt-4">Advanced OSINT Contact Discovery Platform</p>
              </div>
              <Auth onAuthenticated={handleAuthenticated} />
            </div>
          </div>
        </div>
      </ErrorBoundary>
    );
  }

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-gray-900 text-white">
        <Header user={user} onLogout={handleLogout} />
        
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <SearchForm
            onSearch={handleSearch}
            loading={loading}
            error={error}
          />

          {searchResults && (
            <ResultsDisplay
              results={searchResults}
              viewMode={viewMode}
              onViewModeChange={setViewMode}
            />
          )}

          {searchHistory.length > 0 && (
            <SearchHistory
              history={searchHistory}
              onItemClick={handleHistoryClick}
            />
          )}

          {/* WebSocket Connection Status */}
          <div className="fixed bottom-4 right-4">
            <div className={`px-3 py-1 rounded-full text-xs ${
              isConnected ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
            }`}>
              {isConnected ? 'Connected' : 'Disconnected'}
            </div>
          </div>
        </main>
      </div>
    </ErrorBoundary>
  );
}

export default App;
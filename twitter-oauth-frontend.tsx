// Twitter OAuth Frontend Integration for reCONTACT
// Add these components to your rloveution-frontend.tsx file

import React, { useState, useEffect } from 'react';
import { Twitter, User, LogOut, Shield } from 'lucide-react';

// Types
interface TwitterUser {
  user_id: string;
  username: string;
  name: string;
  email?: string;
  verified: boolean;
  profile_image: string;
  provider: string;
}

interface AuthState {
  isAuthenticated: boolean;
  user: TwitterUser | null;
  token: string | null;
}

// Twitter OAuth Hook
const useTwitterAuth = () => {
  const [authState, setAuthState] = useState<AuthState>({
    isAuthenticated: false,
    user: null,
    token: null
  });
  
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Check for existing session on mount
  useEffect(() => {
    const token = localStorage.getItem('twitter_token');
    if (token) {
      fetchUserInfo(token);
    }
  }, []);

  // Handle OAuth callback
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const token = urlParams.get('token');
    
    if (token) {
      localStorage.setItem('twitter_token', token);
      setAuthState(prev => ({ ...prev, token }));
      fetchUserInfo(token);
      
      // Clean up URL
      window.history.replaceState({}, document.title, window.location.pathname);
    }
  }, []);

  const fetchUserInfo = async (token: string) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`${API_URL}/auth/twitter/user`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        const user = await response.json();
        setAuthState({
          isAuthenticated: true,
          user,
          token
        });
      } else {
        throw new Error('Failed to fetch user info');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed');
      localStorage.removeItem('twitter_token');
      setAuthState({
        isAuthenticated: false,
        user: null,
        token: null
      });
    } finally {
      setLoading(false);
    }
  };

  const login = () => {
    setLoading(true);
    setError(null);
    window.location.href = `${API_URL}/auth/twitter`;
  };

  const logout = async () => {
    try {
      setLoading(true);
      setError(null);
      
      if (authState.token) {
        await fetch(`${API_URL}/auth/logout`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${authState.token}`
          }
        });
      }
      
      localStorage.removeItem('twitter_token');
      setAuthState({
        isAuthenticated: false,
        user: null,
        token: null
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Logout failed');
    } finally {
      setLoading(false);
    }
  };

  return {
    ...authState,
    loading,
    error,
    login,
    logout
  };
};

// Twitter Login Button Component
const TwitterLoginButton: React.FC = () => {
  const { login, loading } = useTwitterAuth();

  return (
    <button
      onClick={login}
      disabled={loading}
      className="flex items-center justify-center w-full px-4 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
    >
      {loading ? (
        <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
      ) : (
        <Twitter className="w-5 h-5 mr-2" />
      )}
      {loading ? 'Connecting...' : 'Login with Twitter'}
    </button>
  );
};

// User Profile Component
const TwitterUserProfile: React.FC = () => {
  const { user, logout, loading } = useTwitterAuth();

  if (!user) return null;

  return (
    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <img
            src={user.profile_image}
            alt={user.name}
            className="w-10 h-10 rounded-full"
          />
          <div>
            <div className="flex items-center space-x-2">
              <span className="text-white font-medium">{user.name}</span>
              {user.verified && (
                <Shield className="w-4 h-4 text-blue-500" />
              )}
            </div>
            <span className="text-gray-400 text-sm">@{user.username}</span>
          </div>
        </div>
        
        <button
          onClick={logout}
          disabled={loading}
          className="flex items-center px-3 py-1 text-gray-400 hover:text-white transition-colors"
        >
          <LogOut className="w-4 h-4 mr-1" />
          Logout
        </button>
      </div>
    </div>
  );
};

// Enhanced Search Component with Authentication
const EnhancedSearchForm: React.FC = () => {
  const [query, setQuery] = useState('');
  const [deepSearch, setDeepSearch] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  const { isAuthenticated, token } = useTwitterAuth();

  const handleEnhancedSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!query.trim()) return;
    
    try {
      setLoading(true);
      setError(null);
      
      const endpoint = isAuthenticated ? '/search/enhanced' : '/search';
      const headers: Record<string, string> = {
        'Content-Type': 'application/json'
      };
      
      if (token) {
        headers.Authorization = `Bearer ${token}`;
      }
      
      const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          query: query.trim(),
          deep_search: deepSearch
        })
      });

      if (response.ok) {
        const data = await response.json();
        setResults(data);
      } else {
        throw new Error('Search failed');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Authentication Status */}
      <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <User className="w-5 h-5 text-gray-400" />
            <span className="text-gray-300">
              {isAuthenticated ? 'Enhanced Search Available' : 'Standard Search'}
            </span>
          </div>
          
          {isAuthenticated && (
            <div className="flex items-center space-x-2 text-green-400">
              <Shield className="w-4 h-4" />
              <span className="text-sm">Authenticated</span>
            </div>
          )}
        </div>
        
        {isAuthenticated && (
          <p className="text-sm text-gray-400 mt-2">
            Enhanced search includes authenticated Twitter data for better results.
          </p>
        )}
      </div>

      {/* Search Form */}
      <form onSubmit={handleEnhancedSearch} className="space-y-4">
        <div>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Enter name, email, phone, or LinkedIn URL..."
            className="w-full px-4 py-3 bg-gray-800 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
          />
        </div>
        
        <div className="flex items-center space-x-2">
          <input
            type="checkbox"
            id="deepSearch"
            checked={deepSearch}
            onChange={(e) => setDeepSearch(e.target.checked)}
            className="rounded bg-gray-800 border-gray-600 text-blue-500 focus:ring-blue-500 focus:ring-offset-gray-900"
          />
          <label htmlFor="deepSearch" className="text-gray-300">
            Deep Search
            {isAuthenticated && (
              <span className="text-green-400 ml-1">(Enhanced)</span>
            )}
          </label>
        </div>
        
        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="w-full px-4 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? (
            <div className="flex items-center justify-center space-x-2">
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
              <span>Searching...</span>
            </div>
          ) : (
            `Search${isAuthenticated ? ' (Enhanced)' : ''}`
          )}
        </button>
      </form>

      {/* Error Display */}
      {error && (
        <div className="bg-red-900/20 border border-red-500/50 rounded-lg p-4">
          <p className="text-red-400">{error}</p>
        </div>
      )}

      {/* Results Display */}
      {results && (
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h3 className="text-lg font-semibold text-white mb-4">
            Search Results
            {isAuthenticated && (
              <span className="text-green-400 text-sm ml-2">(Enhanced)</span>
            )}
          </h3>
          
          {/* Display enhanced Twitter data if available */}
          {results.social_media?.twitter && (
            <div className="mb-4 p-4 bg-blue-900/20 border border-blue-500/30 rounded-lg">
              <h4 className="text-blue-400 font-medium mb-2">
                Twitter Data (Authenticated)
              </h4>
              <pre className="text-sm text-gray-300 overflow-x-auto">
                {JSON.stringify(results.social_media.twitter, null, 2)}
              </pre>
            </div>
          )}
          
          <pre className="text-sm text-gray-300 overflow-x-auto">
            {JSON.stringify(results, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
};

// Main App Component Integration
const AppWithTwitterAuth: React.FC = () => {
  const { isAuthenticated, user, loading, error } = useTwitterAuth();

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div className="container mx-auto px-4 py-8">
        <header className="mb-8">
          <h1 className="text-3xl font-bold mb-4">reCONTACT</h1>
          <p className="text-gray-400">Advanced OSINT Contact Discovery Platform</p>
        </header>

        {/* Authentication Section */}
        <div className="mb-8">
          {!isAuthenticated ? (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold">Authentication</h2>
              <p className="text-gray-400">
                Login with Twitter for enhanced search capabilities and better results.
              </p>
              <div className="max-w-md">
                <TwitterLoginButton />
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold">Welcome back!</h2>
              <TwitterUserProfile />
            </div>
          )}
          
          {error && (
            <div className="mt-4 bg-red-900/20 border border-red-500/50 rounded-lg p-4">
              <p className="text-red-400">{error}</p>
            </div>
          )}
        </div>

        {/* Search Section */}
        <div>
          <h2 className="text-xl font-semibold mb-4">Contact Search</h2>
          <EnhancedSearchForm />
        </div>
      </div>
    </div>
  );
};

export { useTwitterAuth, TwitterLoginButton, TwitterUserProfile, EnhancedSearchForm, AppWithTwitterAuth };
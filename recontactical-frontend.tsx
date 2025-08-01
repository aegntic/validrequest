import React, { useState, useEffect } from 'react';
import { Search, Download, Copy, Loader2, User, Mail, Phone, Globe, Building, MapPin, ExternalLink, Shield, FileJson, Table } from 'lucide-react';

const RecontacticalRemix = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [deepSearch, setDeepSearch] = useState(false);
  const [error, setError] = useState('');
  const [viewMode, setViewMode] = useState('table'); // 'table' or 'json'
  const [searchHistory, setSearchHistory] = useState([]);

  // API base URL
  const API_URL = process.env.REACT_APP_API_URL || '';

  // Search function
  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setError('Please enter a search query');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await fetch(`${API_URL}/api/v1/public/search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: searchQuery,
          deep_search: deepSearch,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Search failed');
      }

      const data = await response.json();
      setSearchResults(data);
      
      // Add to search history
      setSearchHistory(prev => [data, ...prev.slice(0, 9)]);
    } catch (err) {
      setError(err.message || 'Failed to search. Please try again.');
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  // Copy to clipboard
  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    // You could add a toast notification here
  };

  // Export results
  const exportResults = () => {
    if (!searchResults) return;

    const dataStr = JSON.stringify(searchResults.data, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    
    const exportFileDefaultName = `recontactical_${searchResults.query.replace(/\s+/g, '_')}_${new Date().toISOString()}.json`;
    
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
  };

  // Render contact info in table format
  const renderTableView = () => {
    if (!searchResults || !searchResults.data) return null;

    const { data } = searchResults;

    return (
      <div className="space-y-6">
        {/* Overview Card */}
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-semibold text-white">Contact Overview</h3>
            <div className="flex items-center space-x-2">
              <Shield className="w-5 h-5 text-green-400" />
              <span className="text-sm text-gray-400">
                Confidence: {(data.confidence_score * 100).toFixed(0)}%
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Name */}
            {data.full_name && (
              <div className="flex items-center space-x-3">
                <User className="w-5 h-5 text-blue-400" />
                <div>
                  <p className="text-sm text-gray-400">Full Name</p>
                  <p className="text-white font-medium">{data.full_name}</p>
                </div>
              </div>
            )}

            {/* Company */}
            {data.company && (
              <div className="flex items-center space-x-3">
                <Building className="w-5 h-5 text-purple-400" />
                <div>
                  <p className="text-sm text-gray-400">Company</p>
                  <p className="text-white font-medium">{data.company}</p>
                </div>
              </div>
            )}

            {/* Job Title */}
            {data.job_title && (
              <div className="flex items-center space-x-3">
                <Shield className="w-5 h-5 text-yellow-400" />
                <div>
                  <p className="text-sm text-gray-400">Job Title</p>
                  <p className="text-white font-medium">{data.job_title}</p>
                </div>
              </div>
            )}

            {/* Location */}
            {data.location && (
              <div className="flex items-center space-x-3">
                <MapPin className="w-5 h-5 text-red-400" />
                <div>
                  <p className="text-sm text-gray-400">Location</p>
                  <p className="text-white font-medium">{data.location}</p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Email Addresses */}
        {data.email_addresses && data.email_addresses.length > 0 && (
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
              <Mail className="w-5 h-5 mr-2 text-blue-400" />
              Email Addresses
            </h3>
            <div className="space-y-2">
              {data.email_addresses.map((email, idx) => (
                <div key={idx} className="flex items-center justify-between p-3 bg-gray-900 rounded-lg">
                  <span className="text-gray-300">{email}</span>
                  <button
                    onClick={() => copyToClipboard(email)}
                    className="text-gray-400 hover:text-white transition-colors"
                  >
                    <Copy className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Phone Numbers */}
        {data.phone_numbers && data.phone_numbers.length > 0 && (
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
              <Phone className="w-5 h-5 mr-2 text-green-400" />
              Phone Numbers
            </h3>
            <div className="space-y-2">
              {data.phone_numbers.map((phone, idx) => (
                <div key={idx} className="flex items-center justify-between p-3 bg-gray-900 rounded-lg">
                  <span className="text-gray-300">{phone}</span>
                  <button
                    onClick={() => copyToClipboard(phone)}
                    className="text-gray-400 hover:text-white transition-colors"
                  >
                    <Copy className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Social Profiles */}
        {data.social_profiles && Object.keys(data.social_profiles).length > 0 && (
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
              <Globe className="w-5 h-5 mr-2 text-purple-400" />
              Social Profiles
            </h3>
            <div className="space-y-2">
              {Object.entries(data.social_profiles).map(([platform, url], idx) => (
                <div key={idx} className="flex items-center justify-between p-3 bg-gray-900 rounded-lg">
                  <div className="flex items-center space-x-3">
                    <span className="text-gray-400 capitalize">{platform}</span>
                    <a 
                      href={url} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="text-blue-400 hover:text-blue-300 flex items-center"
                    >
                      <ExternalLink className="w-4 h-4 ml-1" />
                    </a>
                  </div>
                  <button
                    onClick={() => copyToClipboard(url)}
                    className="text-gray-400 hover:text-white transition-colors"
                  >
                    <Copy className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Sources */}
        {data.sources && data.sources.length > 0 && (
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <p className="text-sm text-gray-400">
              Data sources: {data.sources.join(', ')} • 
              Last updated: {new Date(data.last_updated).toLocaleString()}
            </p>
          </div>
        )}
      </div>
    );
  };

  // Render JSON view
  const renderJsonView = () => {
    if (!searchResults || !searchResults.data) return null;

    return (
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-white">JSON Output</h3>
          <button
            onClick={() => copyToClipboard(JSON.stringify(searchResults.data, null, 2))}
            className="text-gray-400 hover:text-white transition-colors"
          >
            <Copy className="w-5 h-5" />
          </button>
        </div>
        <pre className="bg-gray-900 p-4 rounded-lg overflow-x-auto">
          <code className="text-sm text-gray-300">
            {JSON.stringify(searchResults.data, null, 2)}
          </code>
        </pre>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-lg">R</span>
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
                  recontactical
                </h1>
                <p className="text-xs text-gray-500">by ae.ltd</p>
              </div>
            </div>
            <p className="text-sm text-gray-400">Advanced OSINT Contact Discovery</p>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Search Section */}
        <div className="bg-gray-800 rounded-lg p-6 mb-8 border border-gray-700">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Search Query
              </label>
              <div className="flex space-x-3">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                  placeholder="Enter name, email, phone, or LinkedIn URL..."
                  className="flex-1 px-4 py-3 bg-gray-900 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                />
                <button
                  onClick={handleSearch}
                  disabled={loading}
                  className="px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-lg font-medium hover:from-purple-600 hover:to-pink-600 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
                >
                  {loading ? (
                    <Loader2 className="w-5 h-5 animate-spin" />
                  ) : (
                    <Search className="w-5 h-5" />
                  )}
                  <span>{loading ? 'Searching...' : 'Search'}</span>
                </button>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <label className="flex items-center space-x-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={deepSearch}
                  onChange={(e) => setDeepSearch(e.target.checked)}
                  className="w-4 h-4 text-purple-500 bg-gray-900 border-gray-700 rounded focus:ring-purple-500"
                />
                <span className="text-sm text-gray-300">Enable Deep Search (slower but more comprehensive)</span>
              </label>

              {searchResults && (
                <div className="flex items-center space-x-2">
                  <button
                    onClick={exportResults}
                    className="px-3 py-1 bg-gray-700 text-gray-300 rounded-lg text-sm hover:bg-gray-600 transition-colors flex items-center space-x-1"
                  >
                    <Download className="w-4 h-4" />
                    <span>Export</span>
                  </button>
                </div>
              )}
            </div>
          </div>

          {error && (
            <div className="mt-4 p-3 bg-red-900/20 border border-red-800 rounded-lg text-red-400 text-sm">
              {error}
            </div>
          )}
        </div>

        {/* Results Section */}
        {searchResults && (
          <div className="space-y-6">
            {/* View Mode Toggle */}
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold text-white">
                Results for: <span className="text-purple-400">{searchResults.query}</span>
              </h2>
              <div className="flex items-center space-x-2 bg-gray-800 rounded-lg p-1">
                <button
                  onClick={() => setViewMode('table')}
                  className={`px-3 py-1 rounded-md text-sm font-medium transition-colors ${
                    viewMode === 'table'
                      ? 'bg-purple-500 text-white'
                      : 'text-gray-400 hover:text-white'
                  }`}
                >
                  <Table className="w-4 h-4 inline mr-1" />
                  Table
                </button>
                <button
                  onClick={() => setViewMode('json')}
                  className={`px-3 py-1 rounded-md text-sm font-medium transition-colors ${
                    viewMode === 'json'
                      ? 'bg-purple-500 text-white'
                      : 'text-gray-400 hover:text-white'
                  }`}
                >
                  <FileJson className="w-4 h-4 inline mr-1" />
                  JSON
                </button>
              </div>
            </div>

            {/* Search Metadata */}
            <div className="flex items-center space-x-4 text-sm text-gray-400">
              <span>Status: {searchResults.status}</span>
              <span>•</span>
              <span>Search time: {searchResults.search_time.toFixed(2)}s</span>
              <span>•</span>
              <span>{searchResults.cached ? 'Cached result' : 'Fresh search'}</span>
            </div>

            {/* Results Display */}
            {viewMode === 'table' ? renderTableView() : renderJsonView()}
          </div>
        )}

        {/* Search History */}
        {searchHistory.length > 0 && (
          <div className="mt-12">
            <h3 className="text-lg font-semibold text-gray-300 mb-4">Recent Searches</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {searchHistory.map((item, idx) => (
                <div
                  key={idx}
                  className="bg-gray-800 rounded-lg p-4 border border-gray-700 cursor-pointer hover:border-purple-500 transition-colors"
                  onClick={() => {
                    setSearchQuery(item.query);
                    setSearchResults(item);
                  }}
                >
                  <p className="text-white font-medium truncate">{item.query}</p>
                  <p className="text-sm text-gray-400 mt-1">
                    {item.data.full_name || item.data.email_addresses[0] || 'Unknown'}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default RecontacticalRemix;
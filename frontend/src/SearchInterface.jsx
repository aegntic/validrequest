import React, { useState } from 'react';
import { Search, User, Mail, Phone, Globe, Loader, AlertCircle, CheckCircle } from 'lucide-react';

const API_URL = 'https://giuyocjmgwzfbkammehu.supabase.co/functions/v1/osint-search';
const API_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImdpdXlvY2ptZ3d6ZmJrYW1tZWh1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTExOTk3MjIsImV4cCI6MjA2Njc3NTcyMn0.7p1hDET8h3ABpoOle21o1nyUq89lCWacgSz2OKc-xjE';

function SearchInterface() {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [deepSearch, setDeepSearch] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${API_KEY}`
        },
        body: JSON.stringify({ 
          query: query.trim(), 
          deep_search: deepSearch 
        })
      });

      if (!response.ok) {
        throw new Error(`Search failed: ${response.status}`);
      }

      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getConfidenceColor = (score) => {
    if (score >= 0.8) return 'text-green-400';
    if (score >= 0.6) return 'text-yellow-400';
    return 'text-red-400';
  };

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100">
      <div className="container mx-auto px-4 py-8 max-w-4xl">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
            reconTACT
          </h1>
          <p className="text-gray-400 text-lg">
            Advanced OSINT Contact Discovery Platform
          </p>
        </div>

        <form onSubmit={handleSearch} className="mb-8">
          <div className="relative">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter name, email, phone, or LinkedIn URL..."
              className="w-full px-6 py-4 pr-32 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500 transition-colors"
            />
            <div className="absolute right-2 top-1/2 transform -translate-y-1/2 flex items-center gap-2">
              <label className="flex items-center gap-2 text-sm text-gray-400">
                <input
                  type="checkbox"
                  checked={deepSearch}
                  onChange={(e) => setDeepSearch(e.target.checked)}
                  className="rounded border-gray-600 bg-gray-700 text-cyan-500 focus:ring-cyan-500"
                />
                Deep Search
              </label>
              <button
                type="submit"
                disabled={loading || !query.trim()}
                className="px-6 py-2 bg-cyan-600 hover:bg-cyan-700 disabled:bg-gray-700 disabled:cursor-not-allowed rounded-lg font-medium transition-colors flex items-center gap-2"
              >
                {loading ? (
                  <>
                    <Loader className="w-4 h-4 animate-spin" />
                    Searching...
                  </>
                ) : (
                  <>
                    <Search className="w-4 h-4" />
                    Search
                  </>
                )}
              </button>
            </div>
          </div>
        </form>

        {error && (
          <div className="mb-8 p-4 bg-red-900/20 border border-red-800 rounded-lg flex items-center gap-3">
            <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0" />
            <p className="text-red-400">{error}</p>
          </div>
        )}

        {results && (
          <div className="space-y-6">
            <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-2xl font-semibold">Contact Information</h2>
                <div className={`flex items-center gap-2 ${getConfidenceColor(results.confidence_score)}`}>
                  <CheckCircle className="w-5 h-5" />
                  <span className="font-medium">
                    {Math.round(results.confidence_score * 100)}% Confidence
                  </span>
                </div>
              </div>

              <div className="grid gap-4">
                {results.full_name && (
                  <div className="flex items-center gap-3">
                    <User className="w-5 h-5 text-gray-500" />
                    <div>
                      <p className="text-sm text-gray-400">Full Name</p>
                      <p className="text-lg">{results.full_name}</p>
                    </div>
                  </div>
                )}

                {results.emails && results.emails.length > 0 && (
                  <div className="flex items-start gap-3">
                    <Mail className="w-5 h-5 text-gray-500 mt-1" />
                    <div>
                      <p className="text-sm text-gray-400">Email Addresses</p>
                      {results.emails.map((email, idx) => (
                        <p key={idx} className="text-lg">
                          <a href={`mailto:${email}`} className="text-cyan-400 hover:text-cyan-300">
                            {email}
                          </a>
                        </p>
                      ))}
                    </div>
                  </div>
                )}

                {results.phone_numbers && results.phone_numbers.length > 0 && (
                  <div className="flex items-start gap-3">
                    <Phone className="w-5 h-5 text-gray-500 mt-1" />
                    <div>
                      <p className="text-sm text-gray-400">Phone Numbers</p>
                      {results.phone_numbers.map((phone, idx) => (
                        <p key={idx} className="text-lg">
                          <a href={`tel:${phone}`} className="text-cyan-400 hover:text-cyan-300">
                            {phone}
                          </a>
                        </p>
                      ))}
                    </div>
                  </div>
                )}

                {results.social_profiles && Object.keys(results.social_profiles).length > 0 && (
                  <div className="flex items-start gap-3">
                    <Globe className="w-5 h-5 text-gray-500 mt-1" />
                    <div className="flex-1">
                      <p className="text-sm text-gray-400 mb-2">Social Profiles</p>
                      <div className="space-y-1">
                        {Object.entries(results.social_profiles).map(([platform, url]) => (
                          <div key={platform} className="flex items-center gap-2">
                            <span className="capitalize text-gray-400">{platform}:</span>
                            <a 
                              href={url} 
                              target="_blank" 
                              rel="noopener noreferrer"
                              className="text-cyan-400 hover:text-cyan-300 break-all"
                            >
                              {url}
                            </a>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>

              {results.metadata && (
                <div className="mt-6 pt-6 border-t border-gray-700">
                  <p className="text-sm text-gray-500">
                    Search completed at {new Date(results.metadata.search_timestamp).toLocaleString()}
                  </p>
                  <p className="text-sm text-gray-500">
                    Sources checked: {results.metadata.sources_checked.join(', ')}
                  </p>
                </div>
              )}
            </div>

            <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
              <details className="cursor-pointer">
                <summary className="text-sm text-gray-400 hover:text-gray-300">
                  View Raw JSON Response
                </summary>
                <pre className="mt-4 p-4 bg-gray-900 rounded-lg overflow-auto text-xs text-gray-300">
                  {JSON.stringify(results, null, 2)}
                </pre>
              </details>
            </div>
          </div>
        )}

        {!results && !error && !loading && (
          <div className="text-center text-gray-500 mt-16">
            <Search className="w-16 h-16 mx-auto mb-4 opacity-50" />
            <p>Enter a search query to discover contact information</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default SearchInterface;
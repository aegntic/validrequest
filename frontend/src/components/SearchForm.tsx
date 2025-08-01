import React, { useState, useEffect } from 'react';
import { Search, Loader2, AlertCircle, Info, Shield, Zap } from 'lucide-react';

interface SearchFormProps {
  onSearch: (query: string, deepSearch: boolean) => void;
  loading: boolean;
  error: string;
}

interface QueryType {
  type: 'email' | 'phone' | 'linkedin' | 'name' | 'unknown';
  confidence: number;
}

const SearchForm: React.FC<SearchFormProps> = ({ onSearch, loading, error }) => {
  const [query, setQuery] = useState('');
  const [deepSearch, setDeepSearch] = useState(false);
  const [touched, setTouched] = useState(false);
  const [queryType, setQueryType] = useState<QueryType>({ type: 'unknown', confidence: 0 });
  const [showError, setShowError] = useState(false);

  // Detect query type
  const detectQueryType = (value: string): QueryType => {
    const trimmed = value.trim();
    
    // Email pattern
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (emailRegex.test(trimmed)) {
      return { type: 'email', confidence: 100 };
    }
    
    // Phone pattern (various formats)
    const phoneRegex = /^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{4,6}$/;
    if (phoneRegex.test(trimmed.replace(/\s/g, ''))) {
      return { type: 'phone', confidence: 90 };
    }
    
    // LinkedIn URL
    if (trimmed.includes('linkedin.com/in/') || trimmed.includes('linkedin.com/company/')) {
      return { type: 'linkedin', confidence: 100 };
    }
    
    // Name (at least two words)
    const nameRegex = /^[a-zA-Z]+\s+[a-zA-Z]+(\s+[a-zA-Z]+)*$/;
    if (nameRegex.test(trimmed)) {
      return { type: 'name', confidence: 80 };
    }
    
    return { type: 'unknown', confidence: 0 };
  };

  // Update query type when input changes
  useEffect(() => {
    if (query.length > 2) {
      setQueryType(detectQueryType(query));
    } else {
      setQueryType({ type: 'unknown', confidence: 0 });
    }
  }, [query]);

  // Handle error display
  useEffect(() => {
    if (error) {
      setShowError(true);
      const timer = setTimeout(() => setShowError(false), 5000);
      return () => clearTimeout(timer);
    }
  }, [error]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setTouched(true);
    
    if (!query.trim()) {
      return;
    }
    
    if (queryType.type === 'unknown' && query.length < 3) {
      return;
    }
    
    onSearch(query, deepSearch);
  };

  const validateQuery = (): string => {
    if (!touched) return '';
    if (!query.trim()) return 'Please enter a search query';
    if (queryType.type === 'unknown' && query.length < 3) {
      return 'Query too short - try a full name, email, phone number, or LinkedIn URL';
    }
    return '';
  };

  const getPlaceholderText = (): string => {
    const examples = [
      "John Doe",
      "john.doe@example.com", 
      "+1 (555) 123-4567",
      "linkedin.com/in/johndoe"
    ];
    return `Try: ${examples[Math.floor(Date.now() / 10000) % examples.length]}`;
  };

  return (
    <div className="bg-gray-800/90 backdrop-blur-sm rounded-lg p-6 mb-8 border border-gray-700 shadow-xl">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <div className="flex items-center justify-between mb-2">
            <label className="block text-sm font-medium text-gray-300">
              Search Query
            </label>
            {query && queryType.type !== 'unknown' && (
              <div className="flex items-center gap-2 text-xs">
                <div className={`flex items-center gap-1 px-2 py-1 rounded-full ${
                  queryType.confidence >= 90 
                    ? 'bg-green-500/20 text-green-400' 
                    : 'bg-blue-500/20 text-blue-400'
                }`}>
                  {queryType.type === 'email' && '✉️ Email detected'}
                  {queryType.type === 'phone' && '📱 Phone detected'}
                  {queryType.type === 'linkedin' && '💼 LinkedIn URL detected'}
                  {queryType.type === 'name' && '👤 Name detected'}
                </div>
              </div>
            )}
          </div>
          
          <div className="relative">
            <div className="flex space-x-3">
              <div className="flex-1 relative">
                <input
                  type="text"
                  value={query}
                  onChange={(e) => {
                    setQuery(e.target.value);
                    if (!touched && e.target.value) setTouched(true);
                  }}
                  onBlur={() => setTouched(true)}
                  placeholder={getPlaceholderText()}
                  className={`w-full px-4 py-3 bg-gray-900 border rounded-lg text-white placeholder-gray-500 transition-all focus:outline-none focus:ring-2 ${
                    validateQuery() 
                      ? 'border-red-500 focus:ring-red-500' 
                      : queryType.type !== 'unknown'
                      ? 'border-green-500/50 focus:ring-green-500'
                      : 'border-gray-700 focus:ring-purple-500'
                  }`}
                  disabled={loading}
                />
                {query && queryType.type !== 'unknown' && (
                  <div className="absolute right-3 top-1/2 transform -translate-y-1/2">
                    <Shield className="w-5 h-5 text-green-400" />
                  </div>
                )}
              </div>
              
              <button
                type="submit"
                disabled={loading || !!validateQuery()}
                className={`px-6 py-3 rounded-lg font-medium transition-all flex items-center space-x-2 ${
                  loading || !!validateQuery()
                    ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                    : 'bg-gradient-to-r from-purple-500 to-pink-500 text-white hover:from-purple-600 hover:to-pink-600 active:scale-[0.98] shadow-lg hover:shadow-xl'
                }`}
              >
                {loading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    <span>Searching...</span>
                  </>
                ) : (
                  <>
                    <Search className="w-5 h-5" />
                    <span>Search</span>
                  </>
                )}
              </button>
            </div>
            
            {validateQuery() && (
              <p className="mt-1 text-xs text-red-400 flex items-center gap-1">
                <AlertCircle className="w-3 h-3" />
                {validateQuery()}
              </p>
            )}
          </div>

          {/* Search tips */}
          {!query && (
            <div className="mt-3 p-3 bg-gray-700/50 rounded-lg">
              <div className="flex items-start gap-2">
                <Info className="w-4 h-4 text-blue-400 mt-0.5 flex-shrink-0" />
                <div className="text-xs text-gray-400 space-y-1">
                  <p className="font-medium text-gray-300">Search Tips:</p>
                  <ul className="space-y-0.5">
                    <li>• <span className="text-gray-300">Names:</span> Full name for best results</li>
                    <li>• <span className="text-gray-300">Email:</span> Complete email address</li>
                    <li>• <span className="text-gray-300">Phone:</span> Include country code if possible</li>
                    <li>• <span className="text-gray-300">LinkedIn:</span> Paste the full profile URL</li>
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="flex items-center justify-between pt-2">
          <label className="flex items-center space-x-3 cursor-pointer group">
            <div className="relative">
              <input
                type="checkbox"
                checked={deepSearch}
                onChange={(e) => setDeepSearch(e.target.checked)}
                className="w-4 h-4 text-purple-500 bg-gray-900 border-gray-700 rounded focus:ring-purple-500 focus:ring-offset-0"
                disabled={loading}
              />
              {deepSearch && (
                <div className="absolute inset-0 bg-purple-500/20 rounded animate-pulse" />
              )}
            </div>
            <div className="flex items-center gap-2">
              <Zap className={`w-4 h-4 transition-colors ${
                deepSearch ? 'text-purple-400' : 'text-gray-500'
              }`} />
              <span className={`text-sm transition-colors ${
                deepSearch ? 'text-purple-300' : 'text-gray-400'
              }`}>
                Deep Search
              </span>
              <span className="text-xs text-gray-500">
                {deepSearch ? '(Enhanced results, ~30s)' : '(Quick scan, ~5s)'}
              </span>
            </div>
          </label>

          {loading && (
            <div className="flex items-center gap-2 text-xs text-gray-400">
              <div className="flex space-x-1">
                <div className="w-1 h-1 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '0ms'}} />
                <div className="w-1 h-1 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '150ms'}} />
                <div className="w-1 h-1 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '300ms'}} />
              </div>
              <span>Processing OSINT sources</span>
            </div>
          )}
        </div>
      </form>

      {error && showError && (
        <div className={`mt-4 p-3 bg-red-900/20 border border-red-800 rounded-lg text-red-400 text-sm flex items-start gap-2 ${
          showError ? 'animate-shake' : ''
        }`}>
          <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
          <div>
            <p className="font-medium">Search Error</p>
            <p className="text-xs mt-0.5 text-red-400/80">{error}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default SearchForm;
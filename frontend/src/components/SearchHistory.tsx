import React from 'react';
import { Clock, Search } from 'lucide-react';
import { SearchHistoryItem } from '../types';

interface SearchHistoryProps {
  history: SearchHistoryItem[];
  onItemClick: (item: SearchHistoryItem) => void;
}

const SearchHistory: React.FC<SearchHistoryProps> = ({ history, onItemClick }) => {
  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins} minutes ago`;
    if (diffMins < 1440) return `${Math.floor(diffMins / 60)} hours ago`;
    return date.toLocaleDateString();
  };

  return (
    <div className="mt-12">
      <h3 className="text-lg font-semibold text-gray-300 mb-4 flex items-center">
        <Clock className="w-5 h-5 mr-2" />
        Recent Searches
      </h3>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {history.map((item) => (
          <div
            key={item.id}
            className="bg-gray-800 rounded-lg p-4 border border-gray-700 cursor-pointer hover:border-purple-500 transition-colors group"
            onClick={() => onItemClick(item)}
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-white font-medium truncate group-hover:text-purple-400 transition-colors">
                  {item.query}
                </p>
                <p className="text-sm text-gray-400 mt-1">
                  {formatTimestamp(item.timestamp)}
                </p>
              </div>
              <Search className="w-4 h-4 text-gray-500 group-hover:text-purple-400 transition-colors" />
            </div>
            {item.resultCount > 0 && (
              <p className="text-xs text-gray-500 mt-2">
                {item.resultCount} result{item.resultCount > 1 ? 's' : ''} found
              </p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default SearchHistory;
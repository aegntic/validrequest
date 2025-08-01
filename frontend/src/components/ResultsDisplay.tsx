import React, { useState, useEffect } from 'react';
import { Table, FileJson, Download, Shield, Clock, Database, Zap, CheckCircle, XCircle, AlertCircle, Loader2, Search } from 'lucide-react';
import { SearchResult } from '../types';
import ResultsTable from './ResultsTable';
import ResultsJson from './ResultsJson';
import { exportSearchResults } from '../services/api';

interface ResultsDisplayProps {
  results: SearchResult;
  viewMode: 'table' | 'json';
  onViewModeChange: (mode: 'table' | 'json') => void;
}

const ResultsDisplay: React.FC<ResultsDisplayProps> = ({
  results,
  viewMode,
  onViewModeChange,
}) => {
  const [exporting, setExporting] = useState(false);
  const [exportSuccess, setExportSuccess] = useState(false);
  const [processingTime, setProcessingTime] = useState(0);

  // Track processing time for pending/processing status
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (results.status === 'pending' || results.status === 'processing') {
      const startTime = Date.now();
      interval = setInterval(() => {
        setProcessingTime((Date.now() - startTime) / 1000);
      }, 100);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [results.status]);

  const handleExport = async () => {
    setExporting(true);
    setExportSuccess(false);
    try {
      const { data, filename } = await exportSearchResults('json', [results.search_id]);
      
      // Create download link
      const dataStr = JSON.stringify(data, null, 2);
      const dataUri = 'data:application/json;charset=utf-8,' + encodeURIComponent(dataStr);
      
      const linkElement = document.createElement('a');
      linkElement.setAttribute('href', dataUri);
      linkElement.setAttribute('download', filename);
      linkElement.click();
      
      setExportSuccess(true);
      setTimeout(() => setExportSuccess(false), 3000);
    } catch (error) {
      console.error('Export failed:', error);
    } finally {
      setExporting(false);
    }
  };

  const getConfidenceColor = (score: number): string => {
    if (score >= 0.8) return 'text-green-400';
    if (score >= 0.6) return 'text-blue-400';
    if (score >= 0.4) return 'text-yellow-400';
    return 'text-orange-400';
  };

  const getStatusIcon = () => {
    switch (results.status) {
      case 'completed':
        return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'failed':
        return <XCircle className="w-4 h-4 text-red-400" />;
      case 'processing':
      case 'pending':
        return <Loader2 className="w-4 h-4 text-purple-400 animate-spin" />;
      default:
        return <AlertCircle className="w-4 h-4 text-gray-400" />;
    }
  };  return (
    <div className="space-y-6 animate-fadeIn">
      {/* View Mode Toggle and Export */}
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-white flex items-center gap-2">
          <span>Results for:</span>
          <span className="text-purple-400 bg-purple-500/10 px-3 py-1 rounded-lg">
            {results.query}
          </span>
        </h2>
        <div className="flex items-center space-x-4">
          <button
            onClick={handleExport}
            disabled={exporting || results.status !== 'completed' || !results.data}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center space-x-2 ${
              exporting || results.status !== 'completed' || !results.data
                ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                : exportSuccess
                ? 'bg-green-600 text-white'
                : 'bg-gray-700 text-gray-300 hover:bg-gray-600 hover:text-white'
            }`}
          >
            {exporting ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : exportSuccess ? (
              <CheckCircle className="w-4 h-4" />
            ) : (
              <Download className="w-4 h-4" />
            )}
            <span>{exporting ? 'Exporting...' : exportSuccess ? 'Exported!' : 'Export'}</span>
          </button>
          
          <div className="flex items-center bg-gray-800 rounded-lg p-1">
            <button
              onClick={() => onViewModeChange('table')}
              className={`px-4 py-1.5 rounded-md text-sm font-medium transition-all ${
                viewMode === 'table'
                  ? 'bg-purple-500 text-white shadow-lg'
                  : 'text-gray-400 hover:text-white hover:bg-gray-700'
              }`}
            >
              <Table className="w-4 h-4 inline mr-1.5" />
              Table
            </button>
            <button
              onClick={() => onViewModeChange('json')}
              className={`px-4 py-1.5 rounded-md text-sm font-medium transition-all ${
                viewMode === 'json'
                  ? 'bg-purple-500 text-white shadow-lg'
                  : 'text-gray-400 hover:text-white hover:bg-gray-700'
              }`}
            >
              <FileJson className="w-4 h-4 inline mr-1.5" />
              JSON
            </button>
          </div>
        </div>
      </div>

      {/* Enhanced Search Metadata */}
      <div className="flex flex-wrap items-center gap-4 text-sm">
        <div className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-800 rounded-lg">
          {getStatusIcon()}
          <span className={`font-medium ${
            results.status === 'completed' ? 'text-green-400' :
            results.status === 'failed' ? 'text-red-400' :
            results.status === 'processing' || results.status === 'pending' ? 'text-purple-400' :
            'text-gray-400'
          }`}>
            {results.status.charAt(0).toUpperCase() + results.status.slice(1)}
          </span>
        </div>
        
        {(results.status === 'processing' || results.status === 'pending') && (
          <div className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-800 rounded-lg">
            <Clock className="w-4 h-4 text-blue-400" />
            <span className="text-gray-300">{processingTime.toFixed(1)}s</span>
          </div>
        )}
        
        {results.search_time && results.status === 'completed' && (
          <div className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-800 rounded-lg">
            <Zap className="w-4 h-4 text-yellow-400" />
            <span className="text-gray-300">{results.search_time.toFixed(2)}s</span>
          </div>
        )}
        
        {results.cached !== undefined && (
          <div className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-800 rounded-lg">
            <Database className="w-4 h-4 text-purple-400" />
            <span className="text-gray-300">
              {results.cached ? 'Cached' : 'Fresh'} result
            </span>
          </div>
        )}
        
        {results.data?.confidence_score !== undefined && (
          <div className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-800 rounded-lg">
            <Shield className={`w-4 h-4 ${getConfidenceColor(results.data.confidence_score)}`} />
            <span className={`font-medium ${getConfidenceColor(results.data.confidence_score)}`}>
              {(results.data.confidence_score * 100).toFixed(0)}% confidence
            </span>
          </div>
        )}
      </div>

      {/* Enhanced Results Display */}
      {results.status === 'processing' || results.status === 'pending' ? (
        <div className="bg-gray-800/50 backdrop-blur-sm rounded-lg p-12 border border-gray-700 text-center">
          <div className="max-w-sm mx-auto">
            {/* Animated OSINT scanner */}
            <div className="relative w-24 h-24 mx-auto mb-6">
              <div className="absolute inset-0 bg-purple-500/20 rounded-full animate-ping" />
              <div className="absolute inset-0 bg-purple-500/40 rounded-full animate-ping animation-delay-200" />
              <div className="relative flex items-center justify-center w-24 h-24 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full">
                <Search className="w-10 h-10 text-white" />
              </div>
            </div>
            
            <h3 className="text-lg font-medium text-white mb-2">
              Scanning OSINT Sources
            </h3>
            <p className="text-gray-400 text-sm mb-4">
              Searching across multiple intelligence databases...
            </p>
            
            {/* Progress indicators */}
            <div className="space-y-2 text-left">
              <div className="flex items-center gap-2 text-xs text-gray-500">
                <div className={`w-2 h-2 rounded-full ${processingTime > 0.5 ? 'bg-green-400' : 'bg-gray-600'}`} />
                <span>Email databases</span>
              </div>
              <div className="flex items-center gap-2 text-xs text-gray-500">
                <div className={`w-2 h-2 rounded-full ${processingTime > 1.0 ? 'bg-green-400' : 'bg-gray-600'}`} />
                <span>Social media profiles</span>
              </div>
              <div className="flex items-center gap-2 text-xs text-gray-500">
                <div className={`w-2 h-2 rounded-full ${processingTime > 1.5 ? 'bg-green-400' : 'bg-gray-600'}`} />
                <span>Professional networks</span>
              </div>
              <div className="flex items-center gap-2 text-xs text-gray-500">
                <div className={`w-2 h-2 rounded-full ${processingTime > 2.0 ? 'bg-green-400 animate-pulse' : 'bg-gray-600'}`} />
                <span>Deep web sources</span>
              </div>
            </div>
          </div>
        </div>
      ) : results.status === 'failed' ? (
        <div className="bg-red-900/20 backdrop-blur-sm rounded-lg p-8 border border-red-800 animate-shake">
          <div className="flex items-start gap-3">
            <XCircle className="w-6 h-6 text-red-400 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-lg font-medium text-red-400 mb-1">Search Failed</h3>
              <p className="text-red-300/80 text-sm">
                {results.error || 'An unexpected error occurred during the search. Please try again.'}
              </p>
              <p className="text-red-300/60 text-xs mt-2">
                If the problem persists, try a different query format or contact support.
              </p>
            </div>
          </div>
        </div>
      ) : results.data ? (
        <div className="animate-fadeIn">
          {viewMode === 'table' ? (
            <ResultsTable data={results.data} />
          ) : (
            <ResultsJson data={results.data} />
          )}
        </div>
      ) : (
        <div className="bg-gray-800/50 backdrop-blur-sm rounded-lg p-8 border border-gray-700">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-6 h-6 text-gray-400 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-lg font-medium text-gray-300 mb-1">No Results Found</h3>
              <p className="text-gray-400 text-sm">
                We couldn't find any information for "{results.query}".
              </p>
              <div className="mt-3 text-xs text-gray-500 space-y-1">
                <p className="font-medium">Try:</p>
                <ul className="list-disc list-inside space-y-0.5 ml-2">
                  <li>Checking the spelling of names</li>
                  <li>Using a complete email address</li>
                  <li>Including area code with phone numbers</li>
                  <li>Enabling deep search for better coverage</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResultsDisplay;
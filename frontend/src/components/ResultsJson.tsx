import React from 'react';
import { Copy } from 'lucide-react';
import { ContactData } from '../types';

interface ResultsJsonProps {
  data: ContactData;
}

const ResultsJson: React.FC<ResultsJsonProps> = ({ data }) => {
  const copyToClipboard = () => {
    const jsonString = JSON.stringify(data, null, 2);
    navigator.clipboard.writeText(jsonString).then(() => {
      console.log('JSON copied to clipboard');
    });
  };

  return (
    <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-white">JSON Output</h3>
        <button
          onClick={copyToClipboard}
          className="text-gray-400 hover:text-white transition-colors"
          title="Copy JSON to clipboard"
        >
          <Copy className="w-5 h-5" />
        </button>
      </div>
      <pre className="bg-gray-900 p-4 rounded-lg overflow-x-auto">
        <code className="text-sm text-gray-300">
          {JSON.stringify(data, null, 2)}
        </code>
      </pre>
    </div>
  );
};

export default ResultsJson;
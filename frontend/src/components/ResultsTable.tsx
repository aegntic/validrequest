import React from 'react';
import { User, Mail, Phone, Globe, Building, MapPin, ExternalLink, Copy } from 'lucide-react';
import { ContactData } from '../types';

interface ResultsTableProps {
  data: ContactData;
}

const ResultsTable: React.FC<ResultsTableProps> = ({ data }) => {
  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text).then(() => {
      // Could add a toast notification here
      console.log('Copied to clipboard:', text);
    });
  };

  return (
    <div className="space-y-6">
      {/* Overview Card */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-semibold text-white">Contact Overview</h3>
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
          )}          {/* Company */}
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
              <Building className="w-5 h-5 text-yellow-400" />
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
      </div>      {/* Email Addresses */}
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
                  title="Copy to clipboard"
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
                  title="Copy to clipboard"
                >
                  <Copy className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}      {/* Social Profiles */}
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
                  title="Copy to clipboard"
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
            Last updated: {data.last_updated ? new Date(data.last_updated).toLocaleString() : 'Recently'}
          </p>
        </div>
      )}
    </div>
  );
};

export default ResultsTable;
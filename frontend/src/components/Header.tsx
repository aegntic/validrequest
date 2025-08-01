import React, { useState, useEffect } from 'react';
import { LogOut, User, Crown, Zap, Shield, AlertCircle, Clock } from 'lucide-react';

interface HeaderProps {
  user?: any;
  onLogout?: () => void;
}

const Header: React.FC<HeaderProps> = ({ user, onLogout }) => {
  const [currentTime, setCurrentTime] = useState(new Date());
  
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 1000);
    return () => clearInterval(timer);
  }, []);
  
  const getTierIcon = (tier: string) => {
    switch (tier) {
      case 'premium':
        return <Crown className="w-4 h-4 text-yellow-400" />;
      case 'pro':
        return <Zap className="w-4 h-4 text-purple-400" />;
      case 'free':
      default:
        return <Shield className="w-4 h-4 text-gray-400" />;
    }
  };
  
  const getTierBadgeClass = (tier: string) => {
    switch (tier) {
      case 'premium':
        return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/50';
      case 'pro':
        return 'bg-purple-500/20 text-purple-400 border-purple-500/50';
      case 'free':
      default:
        return 'bg-gray-700 text-gray-400 border-gray-600';
    }
  };
  
  return (
    <header className="bg-gray-800/95 backdrop-blur-sm border-b border-gray-700 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="relative group">
              <div className="absolute inset-0 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg blur-md opacity-50 group-hover:opacity-75 transition-opacity" />
              <div className="relative w-10 h-10 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg flex items-center justify-center shadow-lg">
                <span className="text-white font-bold text-lg">V</span>
              </div>
            </div>
            <div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
                VALID REQUEST
              </h1>
              <p className="text-xs text-gray-500 flex items-center gap-1">
                reCONTACT // reCONNECT • by ae.ltd
                <span className="text-gray-600">•</span>
                <span className="text-gray-600">{currentTime.toLocaleTimeString()}</span>
              </p>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            {user && (
              <>
                <div className="flex items-center gap-3">
                  {/* User info card */}
                  <div className={`flex items-center gap-2 px-3 py-1.5 rounded-lg border ${getTierBadgeClass(user.rate_limit_tier || 'free')}`}>
                    {getTierIcon(user.rate_limit_tier || 'free')}
                    <div className="flex flex-col">
                      <div className="flex items-center gap-1">
                        <span className="text-sm font-medium text-gray-200">{user.username}</span>
                        {user.is_verified && (
                          <svg className="w-3 h-3 text-blue-400" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                          </svg>
                        )}
                      </div>
                      <span className="text-xs capitalize">
                        {user.rate_limit_tier || 'free'} tier
                      </span>
                    </div>
                  </div>
                  
                  {/* Rate limit status */}
                  {user.rate_limit_remaining !== undefined && (
                    <div className="flex items-center gap-1.5 px-2 py-1 bg-gray-700/50 rounded-lg">
                      <Clock className="w-3.5 h-3.5 text-gray-400" />
                      <span className="text-xs text-gray-400">
                        {user.rate_limit_remaining}/{user.rate_limit_total || 100} searches
                      </span>
                    </div>
                  )}
                  
                  {/* Account status warnings */}
                  {user.account_locked && (
                    <div className="flex items-center gap-1 px-2 py-1 bg-red-500/20 rounded-lg animate-pulse">
                      <AlertCircle className="w-3.5 h-3.5 text-red-400" />
                      <span className="text-xs text-red-400">Locked</span>
                    </div>
                  )}
                </div>
                
                {onLogout && (
                  <button
                    onClick={onLogout}
                    className="group flex items-center gap-2 px-3 py-1.5 text-sm text-gray-300 hover:text-white bg-gray-700/50 hover:bg-gray-700 rounded-lg transition-all"
                  >
                    <LogOut className="w-4 h-4 group-hover:rotate-12 transition-transform" />
                    <span>Logout</span>
                  </button>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
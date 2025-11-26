'use client';

import { motion } from 'framer-motion';
import { Bell, Search, Menu, Sparkles } from 'lucide-react';
import { useUIStore } from '@/store/uiStore';
import { useAuthStore } from '@/store/authStore';
import { useRouter } from 'next/navigation';
import { useState } from 'react';

export default function Header() {
  const { sidebarOpen, setSidebarOpen } = useUIStore();
  const { user } = useAuthStore();
  const router = useRouter();
  const [searchFocused, setSearchFocused] = useState(false);

  return (
    <motion.header
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.4 }}
      className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-[var(--border-primary)] bg-[var(--bg-primary)]/80 backdrop-blur-xl px-6"
    >
      {/* Left Section */}
      <div className="flex items-center gap-4">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="flex h-10 w-10 items-center justify-center rounded-xl bg-[var(--bg-tertiary)] hover:bg-[var(--bg-card-hover)] transition-colors lg:hidden"
        >
          <Menu size={20} className="text-white/70" />
        </motion.button>

        {/* Search Bar */}
        <motion.div 
          className={`hidden md:flex items-center gap-3 rounded-xl px-4 py-2.5 w-80 transition-all duration-300 ${
            searchFocused 
              ? 'bg-[var(--bg-tertiary)] border border-[var(--accent-primary)]/50 shadow-lg shadow-[var(--accent-primary)]/10' 
              : 'bg-[var(--bg-tertiary)] border border-transparent'
          }`}
          animate={{ width: searchFocused ? 400 : 320 }}
        >
          <Search size={18} className={`transition-colors ${searchFocused ? 'text-[var(--accent-primary)]' : 'text-white/30'}`} />
          <input
            type="text"
            placeholder="Rechercher..."
            className="flex-1 bg-transparent text-sm text-white placeholder:text-white/30 outline-none"
            onFocus={() => setSearchFocused(true)}
            onBlur={() => setSearchFocused(false)}
          />
          <kbd className="hidden lg:inline-flex items-center gap-1 px-2 py-0.5 text-[10px] font-medium text-white/30 bg-white/5 rounded">
            ⌘K
          </kbd>
        </motion.div>
      </div>

      {/* Right Section */}
      <div className="flex items-center gap-3">
        {/* AI Assistant Button */}
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="hidden md:flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-violet-600/20 to-purple-600/20 border border-violet-500/20 text-violet-400 text-sm font-medium hover:border-violet-500/40 transition-colors"
        >
          <Sparkles size={16} />
          <span>AI Assistant</span>
        </motion.button>

        {/* Notifications */}
        {user?.user_type === 'client' && (
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => router.push('/notifications')}
            className="relative flex h-10 w-10 items-center justify-center rounded-xl bg-[var(--bg-tertiary)] hover:bg-[var(--bg-card-hover)] transition-colors"
          >
            <Bell size={20} className="text-white/70" />
            <motion.span 
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              className="absolute -top-1 -right-1 flex h-5 w-5 items-center justify-center rounded-full bg-red-500 text-[10px] font-bold text-white"
            >
              3
            </motion.span>
          </motion.button>
        )}

        {/* User Avatar */}
        {user && (
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="flex items-center gap-3 pl-3 pr-4 py-2 rounded-xl bg-[var(--bg-tertiary)] hover:bg-[var(--bg-card-hover)] transition-colors"
            onClick={() => router.push('/profile')}
            title="Mon profil"
          >
            <div 
              className="flex h-8 w-8 items-center justify-center rounded-lg text-white text-sm font-semibold"
              style={{ background: 'var(--gradient-primary)' }}
            >
              {user.first_name?.[0] || user.username[0].toUpperCase()}
            </div>
            <div className="hidden lg:block text-left">
              <p className="text-sm font-medium text-white">
                {user.first_name || user.username}
              </p>
              <p className="text-[10px] text-white/40 capitalize">
                {user.user_type}
              </p>
            </div>
          </motion.button>
        )}
      </div>
    </motion.header>
  );
}

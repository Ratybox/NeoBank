'use client';

import { usePathname, useRouter } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  CreditCard,
  Wallet,
  ArrowLeftRight,
  Bell,
  FileText,
  Users,
  User,
  LogOut,
  ChevronLeft,
  Menu,
  Shield,
  Activity,
  PieChart,
} from 'lucide-react';
import { useAuthStore } from '@/store/authStore';
import { useUIStore } from '@/store/uiStore';
import { cn } from '@/lib/utils';
import { authAPI } from '@/lib/api';

interface NavItem {
  id: string;
  title: string;
  icon: React.ReactNode;
  path: string;
  roles: ('admin' | 'banquier' | 'client')[];
  badge?: number;
}

const navItems: NavItem[] = [
  {
    id: 'dashboard',
    title: 'Tableau de bord',
    icon: <LayoutDashboard size={20} />,
    path: '/dashboard',
    roles: ['admin', 'banquier', 'client'],
  },
  {
    id: 'comptes',
    title: 'Comptes',
    icon: <Wallet size={20} />,
    path: '/comptes',
    roles: ['admin', 'banquier', 'client'],
  },
  {
    id: 'cartes',
    title: 'Cartes',
    icon: <CreditCard size={20} />,
    path: '/cartes',
    roles: ['admin', 'banquier', 'client'],
  },
  {
    id: 'transactions',
    title: 'Transactions',
    icon: <ArrowLeftRight size={20} />,
    path: '/transactions',
    roles: ['admin', 'banquier', 'client'],
  },
  {
    id: 'analytics',
    title: 'Analytiques',
    icon: <PieChart size={20} />,
    path: '/analytics',
    roles: ['admin', 'banquier'],
  },
  {
    id: 'notifications',
    title: 'Notifications',
    icon: <Bell size={20} />,
    path: '/notifications',
    roles: ['client'],
    badge: 3,
  },
  {
    id: 'decisions',
    title: 'Décisions',
    icon: <FileText size={20} />,
    path: '/decisions',
    roles: ['admin', 'banquier'],
  },
  {
    id: 'users',
    title: 'Utilisateurs',
    icon: <Users size={20} />,
    path: '/users',
    roles: ['admin'],
  },
  {
    id: 'monitoring',
    title: 'Monitoring',
    icon: <Activity size={20} />,
    path: '/monitoring',
    roles: ['admin', 'banquier'],
  },
];

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const { sidebarOpen, setSidebarOpen } = useUIStore();

  const userRole = user?.user_type as 'admin' | 'banquier' | 'client' | undefined;
  const filteredNavItems = navItems.filter(
    (item) => userRole && item.roles.includes(userRole)
  );

  const handleLogout = async () => {
    try {
      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        await authAPI.logout(refreshToken);
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      logout();
      router.push('/login');
    }
  };

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  const sidebarVariants = {
    open: { width: 280, transition: { duration: 0.3, ease: [0.4, 0, 0.2, 1] } },
    closed: { width: 80, transition: { duration: 0.3, ease: [0.4, 0, 0.2, 1] } },
  };

  return (
    <>
      {/* Mobile Overlay */}
      <AnimatePresence>
        {sidebarOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSidebarOpen(false)}
            className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden"
          />
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <motion.aside
        variants={sidebarVariants}
        animate={sidebarOpen ? 'open' : 'closed'}
        className="fixed left-0 top-0 z-50 flex h-screen flex-col overflow-hidden border-r border-[var(--border-primary)]"
        style={{
          background: 'var(--sidebar-bg)',
        }}
      >
        {/* Gradient Orbs */}
        <div className="pointer-events-none absolute inset-0 overflow-hidden">
          <div 
            className="absolute -top-20 -left-20 w-60 h-60 rounded-full opacity-20 blur-3xl"
            style={{ background: 'var(--accent-primary)' }}
          />
          <div 
            className="absolute -bottom-40 -right-20 w-80 h-80 rounded-full opacity-10 blur-3xl"
            style={{ background: 'var(--accent-secondary)' }}
          />
        </div>

        {/* Header */}
        <div className="relative flex h-16 items-center justify-between px-4 border-b border-white/5">
          <AnimatePresence mode="wait">
            {sidebarOpen ? (
              <motion.div
                key="logo-full"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex items-center gap-3"
              >
                <div
                  className="flex h-10 w-10 items-center justify-center rounded-xl"
                  style={{
                    background: 'var(--gradient-primary)',
                    boxShadow: '0 0 20px var(--glow-purple)',
                  }}
                >
                  <Shield size={22} className="text-white" />
                </div>
                <div className="flex flex-col">
                  <span className="text-lg font-bold text-white">NeoBank</span>
                  <span className="text-xs text-violet-400/70">v2.0</span>
                </div>
              </motion.div>
            ) : (
              <motion.div
                key="logo-icon"
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                className="mx-auto flex h-10 w-10 items-center justify-center rounded-xl"
                style={{
                  background: 'var(--gradient-primary)',
                  boxShadow: '0 0 20px var(--glow-purple)',
                }}
              >
                <Shield size={22} className="text-white" />
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-3 py-6 overflow-y-auto">
          <AnimatePresence mode="wait">
            {sidebarOpen && (
              <motion.p
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="mb-4 px-3 text-[10px] font-semibold uppercase tracking-[0.2em] text-white/30"
              >
                Menu Principal
              </motion.p>
            )}
          </AnimatePresence>

          <div className="flex flex-col gap-1">
            {filteredNavItems.map((item, index) => {
              const isActive = pathname === item.path;

              return (
                <motion.button
                  key={item.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                  whileHover={{ scale: 1.02, x: 4 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => {
                    router.push(item.path);
                    if (window.innerWidth < 1024) {
                      setSidebarOpen(false);
                    }
                  }}
                  className={cn(
                    'relative flex items-center gap-3 rounded-xl px-3 py-3 transition-all',
                    sidebarOpen ? 'justify-start' : 'justify-center',
                    isActive
                      ? 'text-white'
                      : 'text-white/50 hover:text-white/80'
                  )}
                  style={{
                    background: isActive ? 'rgba(139, 92, 246, 0.15)' : 'transparent',
                  }}
                >
                  {/* Active Indicator */}
                  {isActive && (
                    <motion.div
                      layoutId="activeIndicator"
                      className="absolute left-0 top-1/2 h-8 w-1 -translate-y-1/2 rounded-r-full"
                      style={{
                        background: 'var(--gradient-primary)',
                        boxShadow: '0 0 10px var(--glow-purple)',
                      }}
                    />
                  )}

                  {/* Icon */}
                  <motion.div
                    whileHover={{ rotate: [0, -10, 10, 0] }}
                    transition={{ duration: 0.4 }}
                    className={cn(
                      'flex h-9 w-9 items-center justify-center rounded-lg transition-colors',
                      isActive ? 'bg-white/10' : 'hover:bg-white/5'
                    )}
                  >
                    {item.icon}
                  </motion.div>

                  {/* Text & Badge */}
                  <AnimatePresence mode="wait">
                    {sidebarOpen && (
                      <motion.div
                        initial={{ opacity: 0, width: 0 }}
                        animate={{ opacity: 1, width: 'auto' }}
                        exit={{ opacity: 0, width: 0 }}
                        className="flex flex-1 items-center justify-between overflow-hidden"
                      >
                        <span className="text-sm font-medium whitespace-nowrap">
                          {item.title}
                        </span>
                        {item.badge && (
                          <span className="px-2 py-0.5 text-xs font-bold rounded-full bg-red-500 text-white">
                            {item.badge}
                          </span>
                        )}
                      </motion.div>
                    )}
                  </AnimatePresence>

                  {/* Hover Glow */}
                  <motion.div
                    initial={{ opacity: 0 }}
                    whileHover={{ opacity: 0.1 }}
                    className="absolute inset-0 rounded-xl"
                    style={{
                      background: 'var(--gradient-primary)',
                    }}
                  />
                </motion.button>
              );
            })}
          </div>
        </nav>

        {/* User Section */}
        <div className="border-t border-white/5 p-3">
          {sidebarOpen && user && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="mb-3 rounded-xl bg-white/5 p-3 backdrop-blur-sm"
            >
              <div className="flex items-center gap-3">
                <div 
                  className="flex h-10 w-10 items-center justify-center rounded-full text-white font-semibold"
                  style={{ background: 'var(--gradient-primary)' }}
                >
                  {user.first_name?.[0] || user.username[0].toUpperCase()}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-white truncate">
                    {user.first_name && user.last_name
                      ? `${user.first_name} ${user.last_name}`
                      : user.username}
                  </p>
                  <p className="text-xs text-white/40 capitalize">
                    {user.user_type === 'client' ? 'Client' : user.user_type === 'banquier' ? 'Banquier' : 'Admin'}
                  </p>
                </div>
              </div>
            </motion.div>
          )}

          {/* Profile Link */}
          {user && (
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => {
                router.push('/profile');
                if (window.innerWidth < 1024) {
                  setSidebarOpen(false);
                }
              }}
              className={cn(
                'flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-white/50 hover:text-white/80 hover:bg-white/5 transition-colors mb-2',
                sidebarOpen ? 'justify-start' : 'justify-center'
              )}
            >
              <User size={20} />
              {sidebarOpen && <span className="text-sm font-medium">Mon profil</span>}
            </motion.button>
          )}

          {/* Toggle Button */}
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={toggleSidebar}
            className="flex w-full items-center justify-center gap-2 rounded-xl py-2.5 text-white/40 hover:text-white/60 hover:bg-white/5 transition-colors"
          >
            {sidebarOpen ? (
              <>
                <ChevronLeft size={18} />
                <span className="text-sm">Réduire</span>
              </>
            ) : (
              <Menu size={18} />
            )}
          </motion.button>

          {/* Logout Button */}
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={handleLogout}
            className={cn(
              'mt-2 flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-red-400/80 hover:text-red-400 hover:bg-red-500/10 transition-colors',
              sidebarOpen ? 'justify-start' : 'justify-center'
            )}
          >
            <LogOut size={20} />
            {sidebarOpen && <span className="text-sm font-medium">Déconnexion</span>}
          </motion.button>
        </div>

        {/* Live Status */}
        <AnimatePresence>
          {sidebarOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="border-t border-white/5 p-4"
            >
              <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/20 p-3">
                <div className="flex items-center gap-2 text-xs text-emerald-400">
                  <div className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
                  Système opérationnel
                </div>
                <p className="mt-1 text-[10px] text-white/40">
                  Dernière mise à jour: maintenant
                </p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.aside>
    </>
  );
}

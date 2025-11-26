'use client';

import { useEffect, useState } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuthStore } from '@/store/authStore';
import { useUIStore } from '@/store/uiStore';
import Sidebar from '@/components/Sidebar';
import Header from '@/components/Header';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const { isAuthenticated } = useAuthStore();
  const { sidebarOpen } = useUIStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!isAuthenticated && pathname !== '/login' && pathname !== '/register') {
      router.push('/login');
    }
  }, [isAuthenticated, pathname, router]);

  if (pathname === '/login' || pathname === '/register') {
    return <>{children}</>;
  }

  if (!isAuthenticated) {
    return null;
  }

  // Prévenir l'hydratation mismatch en utilisant une valeur par défaut côté serveur
  const sidebarMargin = mounted ? (sidebarOpen ? '280px' : '80px') : '280px';

  return (
    <div className="flex min-h-screen bg-mesh">
      {/* Noise Overlay */}
      <div className="noise-overlay" />
      
      <Sidebar />
      
      <motion.div 
        className="flex-1 flex flex-col min-h-screen transition-all duration-300" 
        style={{ marginLeft: sidebarMargin }}
        animate={mounted ? { 
          marginLeft: sidebarOpen ? '280px' : '80px' 
        } : {}}
        transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
      >
        <Header />
        
        <AnimatePresence mode="wait">
          <motion.main
            key={pathname}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
            className="flex-1 p-6 lg:p-8"
          >
            {children}
          </motion.main>
        </AnimatePresence>
      </motion.div>
    </div>
  );
}

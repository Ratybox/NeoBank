'use client';

import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, AlertTriangle, CheckCircle, Archive, Eye, Trash2, Filter } from 'lucide-react';
import { notificationsAPI } from '@/lib/api';
import { SkeletonTransaction } from '@/components/ui/Skeleton';

interface Notification {
  id: number;
  type_alerte: string;
  message: string;
  lu: boolean;
  archivee: boolean;
  date_creation: string;
  transaction_id?: number;
}

export default function NotificationsPage() {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedFilter, setSelectedFilter] = useState<'all' | 'unread' | 'archived'>('all');

  useEffect(() => {
    fetchNotifications();
  }, []);

  const fetchNotifications = async () => {
    try {
      const response = await notificationsAPI.getAll();
      setNotifications(response.data.results || response.data || []);
    } catch (error) {
      console.error('Error fetching notifications:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleMarkAsRead = async (id: number) => {
    try {
      await notificationsAPI.markAsRead(id);
      fetchNotifications();
    } catch (error) {
      console.error('Error marking notification as read:', error);
    }
  };

  const handleArchive = async (id: number) => {
    try {
      await notificationsAPI.archive(id);
      fetchNotifications();
    } catch (error) {
      console.error('Error archiving notification:', error);
    }
  };

  const filteredNotifications = notifications.filter(n => {
    if (selectedFilter === 'unread') return !n.lu;
    if (selectedFilter === 'archived') return n.archivee;
    return !n.archivee;
  });

  const unreadCount = notifications.filter(n => !n.lu && !n.archivee).length;

  const getAlertIcon = (type: string) => {
    switch (type) {
      case 'fraude':
      case 'alerte':
        return <AlertTriangle size={20} className="text-rose-400" />;
      case 'info':
        return <Bell size={20} className="text-blue-400" />;
      default:
        return <Bell size={20} className="text-violet-400" />;
    }
  };

  const getAlertColor = (type: string) => {
    switch (type) {
      case 'fraude':
      case 'alerte':
        return 'border-l-rose-500 bg-rose-500/5';
      case 'info':
        return 'border-l-blue-500 bg-blue-500/5';
      default:
        return 'border-l-violet-500 bg-violet-500/5';
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-4">
        {[...Array(5)].map((_, i) => (
          <SkeletonTransaction key={i} />
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col md:flex-row md:items-center md:justify-between gap-4"
      >
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <Bell className="text-violet-400" size={32} />
            Notifications
            {unreadCount > 0 && (
              <span className="px-2.5 py-1 text-sm font-bold rounded-full bg-rose-500 text-white">
                {unreadCount}
              </span>
            )}
          </h1>
          <p className="text-white/50 mt-1">Alertes et messages importants</p>
        </div>
        
        {/* Filter */}
        <div className="flex items-center gap-2">
          {[
            { id: 'all', label: 'Toutes' },
            { id: 'unread', label: 'Non lues' },
            { id: 'archived', label: 'Archivées' },
          ].map((filter) => (
            <button
              key={filter.id}
              onClick={() => setSelectedFilter(filter.id as any)}
              className={`px-4 py-2 text-sm font-medium rounded-xl transition-all ${
                selectedFilter === filter.id
                  ? 'bg-violet-500 text-white'
                  : 'bg-[var(--bg-tertiary)] text-white/50 hover:text-white'
              }`}
            >
              {filter.label}
            </button>
          ))}
        </div>
      </motion.div>

      {/* Notifications List */}
      <div className="space-y-3">
        <AnimatePresence>
          {filteredNotifications.map((notification, index) => (
            <motion.div
              key={notification.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              transition={{ delay: index * 0.05 }}
              layout
              className={`relative overflow-hidden rounded-2xl border-l-4 ${getAlertColor(notification.type_alerte)} ${
                !notification.lu ? 'bg-[var(--bg-card)]' : 'bg-[var(--bg-tertiary)]/50'
              }`}
            >
              <div className="p-4">
                <div className="flex items-start gap-4">
                  {/* Icon */}
                  <div className={`flex-shrink-0 w-10 h-10 rounded-xl flex items-center justify-center ${
                    notification.type_alerte === 'fraude' ? 'bg-rose-500/10' : 'bg-violet-500/10'
                  }`}>
                    {getAlertIcon(notification.type_alerte)}
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <span className={`badge ${
                        notification.type_alerte === 'fraude' ? 'badge-danger' : 'badge-purple'
                      }`}>
                        {notification.type_alerte}
                      </span>
                      {!notification.lu && (
                        <span className="w-2 h-2 rounded-full bg-violet-500" />
                      )}
                    </div>
                    <p className={`text-sm ${!notification.lu ? 'text-white' : 'text-white/70'}`}>
                      {notification.message}
                    </p>
                    <p className="text-xs text-white/40 mt-2">
                      {new Date(notification.date_creation).toLocaleDateString('fr-FR', {
                        day: 'numeric',
                        month: 'long',
                        year: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </p>
                  </div>

                  {/* Actions */}
                  <div className="flex items-center gap-2">
                    {!notification.lu && (
                      <motion.button
                        whileHover={{ scale: 1.1 }}
                        whileTap={{ scale: 0.9 }}
                        onClick={() => handleMarkAsRead(notification.id)}
                        className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20 transition-colors"
                        title="Marquer comme lu"
                      >
                        <CheckCircle size={16} />
                      </motion.button>
                    )}
                    {!notification.archivee && (
                      <motion.button
                        whileHover={{ scale: 1.1 }}
                        whileTap={{ scale: 0.9 }}
                        onClick={() => handleArchive(notification.id)}
                        className="p-2 rounded-lg bg-white/5 text-white/40 hover:bg-white/10 transition-colors"
                        title="Archiver"
                      >
                        <Archive size={16} />
                      </motion.button>
                    )}
                  </div>
                </div>
              </div>

              {/* Unread indicator */}
              {!notification.lu && (
                <div className="absolute top-0 right-0 w-24 h-24 -translate-y-1/2 translate-x-1/2">
                  <div className="w-full h-full rounded-full bg-violet-500/10 blur-2xl" />
                </div>
              )}
            </motion.div>
          ))}
        </AnimatePresence>

        {filteredNotifications.length === 0 && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-16"
          >
            <Bell size={64} className="mx-auto text-white/20 mb-4" />
            <h3 className="text-xl font-semibold text-white mb-2">
              {selectedFilter === 'archived' ? 'Aucune notification archivée' : 'Aucune notification'}
            </h3>
            <p className="text-white/50">
              {selectedFilter === 'unread' 
                ? 'Toutes vos notifications ont été lues'
                : 'Vous n\'avez pas encore reçu de notifications'}
            </p>
          </motion.div>
        )}
      </div>

      {/* Info Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="bento-item bg-gradient-to-br from-violet-500/10 to-purple-500/10 border-violet-500/20"
      >
        <div className="flex items-start gap-4">
          <div className="w-10 h-10 rounded-xl bg-violet-500/20 flex items-center justify-center flex-shrink-0">
            <AlertTriangle size={20} className="text-violet-400" />
          </div>
          <div>
            <h3 className="font-semibold text-white mb-1">À propos des alertes fraude</h3>
            <p className="text-sm text-white/50">
              Les alertes fraude sont générées automatiquement lorsqu'une transaction suspecte est détectée sur votre compte. 
              Si vous reconnaissez la transaction, vous pouvez la valider. Sinon, contactez immédiatement notre service client.
            </p>
          </div>
        </div>
      </motion.div>
    </div>
  );
}

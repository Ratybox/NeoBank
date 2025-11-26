'use client';

import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { FileText, Plus, CheckCircle, XCircle, Clock, User } from 'lucide-react';
import { decisionsAPI } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';
import { SkeletonTable } from '@/components/ui/Skeleton';

interface Decision {
  id: number;
  action: string;
  notes: string;
  commentaires: string;
  date_decision: string;
  banquier_username: string;
  transaction_id: number;
}

export default function DecisionsPage() {
  const { user } = useAuthStore();
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchDecisions();
  }, []);

  const fetchDecisions = async () => {
    try {
      const response = await decisionsAPI.getAll();
      setDecisions(response.data.results || response.data || []);
    } catch (error) {
      console.error('Error fetching decisions:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getActionBadge = (action: string) => {
    switch (action) {
      case 'approuve':
        return (
          <span className="badge badge-success flex items-center gap-1">
            <CheckCircle size={12} />
            Approuvé
          </span>
        );
      case 'rejete':
        return (
          <span className="badge badge-danger flex items-center gap-1">
            <XCircle size={12} />
            Rejeté
          </span>
        );
      case 'en_attente':
        return (
          <span className="badge badge-warning flex items-center gap-1">
            <Clock size={12} />
            En attente
          </span>
        );
      default:
        return <span className="badge badge-info">{action}</span>;
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <SkeletonTable rows={8} />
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
            <FileText className="text-violet-400" size={32} />
            Décisions
          </h1>
          <p className="text-white/50 mt-1">Historique des décisions sur les transactions</p>
        </div>
        {(user?.user_type === 'banquier' || user?.user_type === 'admin') && (
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => {}}
            className="btn-primary flex items-center gap-2"
          >
            <Plus size={18} />
            Nouvelle décision
          </motion.button>
        )}
      </motion.div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[
          { label: 'Approuvées', value: decisions.filter(d => d.action === 'approuve').length, color: 'emerald' },
          { label: 'Rejetées', value: decisions.filter(d => d.action === 'rejete').length, color: 'rose' },
          { label: 'Total', value: decisions.length, color: 'violet' },
        ].map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="bento-item"
          >
            <p className={`text-3xl font-bold text-${stat.color}-400`}>{stat.value}</p>
            <p className="text-sm text-white/40">{stat.label}</p>
          </motion.div>
        ))}
      </div>

      {/* Decisions List */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bento-item p-0 overflow-hidden"
      >
        <div className="overflow-x-auto">
          <table className="table-dark">
            <thead>
              <tr>
                <th>Transaction</th>
                <th>Banquier</th>
                <th>Action</th>
                <th>Notes</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              <AnimatePresence>
                {decisions.map((decision, index) => (
                  <motion.tr
                    key={decision.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: 20 }}
                    transition={{ delay: index * 0.03 }}
                    layout
                  >
                    <td>
                      <span className="font-mono text-white">#{decision.transaction_id}</span>
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <div className="w-8 h-8 rounded-lg bg-[var(--bg-tertiary)] flex items-center justify-center">
                          <User size={14} className="text-white/40" />
                        </div>
                        <span className="text-white">{decision.banquier_username}</span>
                      </div>
                    </td>
                    <td>{getActionBadge(decision.action)}</td>
                    <td>
                      <p className="text-white/60 max-w-xs truncate">{decision.notes || decision.commentaires || '-'}</p>
                    </td>
                    <td>
                      <span className="text-white/40">
                        {new Date(decision.date_decision).toLocaleDateString('fr-FR', {
                          day: 'numeric',
                          month: 'short',
                          year: 'numeric',
                          hour: '2-digit',
                          minute: '2-digit',
                        })}
                      </span>
                    </td>
                  </motion.tr>
                ))}
              </AnimatePresence>
            </tbody>
          </table>
        </div>

        {decisions.length === 0 && (
          <div className="text-center py-16">
            <FileText size={64} className="mx-auto text-white/20 mb-4" />
            <h3 className="text-xl font-semibold text-white mb-2">Aucune décision</h3>
            <p className="text-white/50">Aucune décision n&apos;a encore été prise</p>
          </div>
        )}
      </motion.div>
    </div>
  );
}

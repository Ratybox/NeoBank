'use client';

import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Activity,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Clock,
  TrendingUp,
  Users,
  CreditCard,
  ArrowRightLeft,
  Shield,
  Eye,
  MoreHorizontal,
  Filter,
  Download,
  RefreshCw
} from 'lucide-react';
import { useAuthStore } from '@/store/authStore';
import { transactionsAPI, comptesAPI, cartesAPI } from '@/lib/api';
import { SkeletonTable } from '@/components/ui/Skeleton';

interface Transaction {
  id: number;
  description: string;
  montant: number;
  date_transaction: string;
  statut: string;
  pays: string;
  compte_source_iban: string;
  flag_fraude: boolean;
}

interface Stats {
  totalTransactions: number;
  pendingTransactions: number;
  flaggedTransactions: number;
  totalVolume: number;
}

export default function BankerDashboard() {
  const { user } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [stats, setStats] = useState<Stats>({
    totalTransactions: 0,
    pendingTransactions: 0,
    flaggedTransactions: 0,
    totalVolume: 0,
  });
  const [liveFeed, setLiveFeed] = useState<Transaction[]>([]);
  const [selectedFilter, setSelectedFilter] = useState('all');

  useEffect(() => {
    fetchData();
    // Simulate live feed updates
    const interval = setInterval(() => {
      if (transactions.length > 0) {
        const randomIndex = Math.floor(Math.random() * transactions.length);
        setLiveFeed(prev => [transactions[randomIndex], ...prev].slice(0, 5));
      }
    }, 5000);
    return () => clearInterval(interval);
  }, [transactions.length]);

  const fetchData = async () => {
    try {
      const [transactionsRes] = await Promise.all([
        transactionsAPI.getAll(),
      ]);

      const txns = transactionsRes.data.results || transactionsRes.data || [];
      setTransactions(txns);

      const total = txns.reduce((sum: number, t: Transaction) => sum + Math.abs(parseFloat(String(t.montant))), 0);
      const pending = txns.filter((t: Transaction) => t.statut === 'en_attente').length;
      const flagged = txns.filter((t: Transaction) => t.flag_fraude || t.statut === 'fraude').length;

      setStats({
        totalTransactions: txns.length,
        pendingTransactions: pending,
        flaggedTransactions: flagged,
        totalVolume: total,
      });

      setLiveFeed(txns.slice(0, 5));
    } catch (error: any) {
      console.error('Error fetching data:', error);
      if (error.response?.status === 429) {
        console.warn('Trop de requêtes. Veuillez patienter quelques instants.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleApprove = async (id: number) => {
    try {
      await transactionsAPI.approve(id);
      fetchData();
    } catch (error) {
      console.error('Error approving transaction:', error);
    }
  };

  const handleReject = async (id: number) => {
    try {
      await transactionsAPI.reject(id);
      fetchData();
    } catch (error) {
      console.error('Error rejecting transaction:', error);
    }
  };

  const filteredTransactions = transactions.filter(t => {
    if (selectedFilter === 'all') return true;
    if (selectedFilter === 'pending') return t.statut === 'en_attente';
    if (selectedFilter === 'flagged') return t.flag_fraude || t.statut === 'fraude';
    if (selectedFilter === 'completed') return t.statut === 'complete';
    return true;
  });

  const getStatusBadge = (transaction: Transaction) => {
    if (transaction.flag_fraude || transaction.statut === 'fraude') {
      return <span className="badge badge-danger">Fraude</span>;
    }
    if (transaction.statut === 'en_attente') {
      return <span className="badge badge-warning">En attente</span>;
    }
    if (transaction.statut === 'complete' || transaction.statut === 'approuve') {
      return <span className="badge badge-success">Validé</span>;
    }
    if (transaction.statut === 'rejete') {
      return <span className="badge badge-danger">Rejeté</span>;
    }
    return <span className="badge badge-info">{transaction.statut}</span>;
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-32 rounded-2xl bg-[var(--bg-card)] shimmer" />
          ))}
        </div>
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
            <Activity className="text-violet-400" size={32} />
            Mission Control
          </h1>
          <p className="text-white/50 mt-1">
            Surveillance des transactions en temps réel
          </p>
        </div>
        <div className="flex items-center gap-3">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={fetchData}
            className="btn-glass flex items-center gap-2"
          >
            <RefreshCw size={18} />
            Actualiser
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="btn-primary flex items-center gap-2"
          >
            <Download size={18} />
            Exporter
          </motion.button>
        </div>
      </motion.div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { 
            label: 'Total Transactions', 
            value: stats.totalTransactions, 
            icon: <ArrowRightLeft size={20} />,
            color: 'violet',
            trend: '+12%'
          },
          { 
            label: 'En Attente', 
            value: stats.pendingTransactions, 
            icon: <Clock size={20} />,
            color: 'amber',
            trend: null
          },
          { 
            label: 'Alertes Fraude', 
            value: stats.flaggedTransactions, 
            icon: <AlertTriangle size={20} />,
            color: 'rose',
            trend: '-8%'
          },
          { 
            label: 'Volume Total', 
            value: stats.totalVolume.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' }), 
            icon: <TrendingUp size={20} />,
            color: 'emerald',
            trend: '+23%'
          },
        ].map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            whileHover={{ y: -4 }}
            className="bento-item card-shine"
          >
            <div className="flex items-start justify-between">
              <div className={`p-2 rounded-xl bg-${stat.color}-500/10`}>
                <div className={`text-${stat.color}-400`}>{stat.icon}</div>
              </div>
              {stat.trend && (
                <span className={`text-xs font-medium px-2 py-1 rounded-full ${
                  stat.trend.startsWith('+') ? 'bg-emerald-500/10 text-emerald-400' : 'bg-rose-500/10 text-rose-400'
                }`}>
                  {stat.trend}
                </span>
              )}
            </div>
            <div className="mt-4">
              <p className="text-2xl font-bold text-white">{stat.value}</p>
              <p className="text-sm text-white/40 mt-1">{stat.label}</p>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Main Table */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="lg:col-span-3 bento-item overflow-hidden p-0"
        >
          {/* Table Header */}
          <div className="flex items-center justify-between p-4 border-b border-[var(--border-primary)]">
            <h3 className="font-semibold text-white">Transactions</h3>
            <div className="flex items-center gap-2">
              <div className="flex items-center gap-1 p-1 rounded-lg bg-[var(--bg-tertiary)]">
                {['all', 'pending', 'flagged', 'completed'].map((filter) => (
                  <button
                    key={filter}
                    onClick={() => setSelectedFilter(filter)}
                    className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all ${
                      selectedFilter === filter
                        ? 'bg-violet-500 text-white'
                        : 'text-white/50 hover:text-white'
                    }`}
                  >
                    {filter === 'all' ? 'Tout' : filter === 'pending' ? 'En attente' : filter === 'flagged' ? 'Fraude' : 'Validé'}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Table */}
          <div className="overflow-x-auto">
            <table className="table-dark">
              <thead>
                <tr>
                  <th>Transaction</th>
                  <th>Montant</th>
                  <th>Date</th>
                  <th>Pays</th>
                  <th>Statut</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <AnimatePresence>
                  {filteredTransactions.slice(0, 10).map((transaction, index) => (
                    <motion.tr
                      key={transaction.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      exit={{ opacity: 0, x: 20 }}
                      transition={{ delay: index * 0.03 }}
                      layout
                    >
                      <td>
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 rounded-xl bg-[var(--bg-tertiary)] flex items-center justify-center">
                            <ArrowRightLeft size={16} className="text-white/40" />
                          </div>
                          <div>
                            <p className="font-medium text-white">{transaction.description || `#${transaction.id}`}</p>
                            <p className="text-xs text-white/40">{transaction.compte_source_iban}</p>
                          </div>
                        </div>
                      </td>
                      <td>
                        <span className={`font-semibold ${
                          parseFloat(String(transaction.montant)) >= 0 ? 'text-emerald-400' : 'text-white'
                        }`}>
                          {parseFloat(String(transaction.montant)).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
                        </span>
                      </td>
                      <td>
                        <span className="text-white/60">
                          {new Date(transaction.date_transaction).toLocaleDateString('fr-FR')}
                        </span>
                      </td>
                      <td>
                        <span className="text-white/60">{transaction.pays}</span>
                      </td>
                      <td>{getStatusBadge(transaction)}</td>
                      <td>
                        <div className="flex items-center gap-2">
                          {(transaction.statut === 'en_attente' || transaction.flag_fraude) && (
                            <>
                              <motion.button
                                whileHover={{ scale: 1.1 }}
                                whileTap={{ scale: 0.9 }}
                                onClick={() => handleApprove(transaction.id)}
                                className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20 transition-colors"
                              >
                                <CheckCircle size={16} />
                              </motion.button>
                              <motion.button
                                whileHover={{ scale: 1.1 }}
                                whileTap={{ scale: 0.9 }}
                                onClick={() => handleReject(transaction.id)}
                                className="p-2 rounded-lg bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition-colors"
                              >
                                <XCircle size={16} />
                              </motion.button>
                            </>
                          )}
                          <motion.button
                            whileHover={{ scale: 1.1 }}
                            whileTap={{ scale: 0.9 }}
                            className="p-2 rounded-lg bg-white/5 text-white/40 hover:bg-white/10 transition-colors"
                          >
                            <Eye size={16} />
                          </motion.button>
                        </div>
                      </td>
                    </motion.tr>
                  ))}
                </AnimatePresence>
              </tbody>
            </table>
          </div>
        </motion.div>

        {/* Live Feed */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bento-item p-0"
        >
          <div className="flex items-center gap-3 p-4 border-b border-[var(--border-primary)]">
            <div className="relative">
              <Activity size={20} className="text-emerald-400" />
              <span className="absolute -top-0.5 -right-0.5 w-2 h-2 bg-emerald-400 rounded-full animate-ping" />
              <span className="absolute -top-0.5 -right-0.5 w-2 h-2 bg-emerald-400 rounded-full" />
            </div>
            <div>
              <h3 className="font-semibold text-white">Live Feed</h3>
              <p className="text-xs text-white/40">Transactions en temps réel</p>
            </div>
          </div>

          <div className="p-4 space-y-3 max-h-[500px] overflow-y-auto">
            <AnimatePresence mode="popLayout">
              {liveFeed.map((transaction, index) => (
                <motion.div
                  key={`${transaction.id}-${index}`}
                  initial={{ opacity: 0, x: 50 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -50 }}
                  transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                  className="p-3 rounded-xl bg-[var(--bg-tertiary)] border border-[var(--border-primary)]"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs text-white/40">
                      {new Date(transaction.date_transaction).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}
                    </span>
                    {transaction.flag_fraude && (
                      <AlertTriangle size={14} className="text-rose-400" />
                    )}
                  </div>
                  <p className="text-sm font-medium text-white truncate">
                    {transaction.description || `Transaction #${transaction.id}`}
                  </p>
                  <p className={`text-sm font-semibold mt-1 ${
                    parseFloat(String(transaction.montant)) >= 0 ? 'text-emerald-400' : 'text-white/70'
                  }`}>
                    {parseFloat(String(transaction.montant)).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
                  </p>
                </motion.div>
              ))}
            </AnimatePresence>

            {liveFeed.length === 0 && (
              <div className="text-center py-8">
                <Activity size={32} className="mx-auto text-white/20 mb-2" />
                <p className="text-white/40 text-sm">Aucune activité récente</p>
              </div>
            )}
          </div>
        </motion.div>
      </div>
    </div>
  );
}


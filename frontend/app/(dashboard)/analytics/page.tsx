'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { PieChart, TrendingUp, TrendingDown, DollarSign, Activity, BarChart3 } from 'lucide-react';
import { transactionsAPI } from '@/lib/api';
import { SkeletonCard } from '@/components/ui/Skeleton';

export default function AnalyticsPage() {
  const [isLoading, setIsLoading] = useState(true);
  const [stats, setStats] = useState({
    totalVolume: 0,
    avgTransaction: 0,
    transactionCount: 0,
    fraudRate: 0,
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const response = await transactionsAPI.getAll();
      const transactions = response.data.results || response.data || [];
      
      const totalVolume = transactions.reduce((sum: number, t: { montant: number | string }) => sum + Math.abs(parseFloat(String(t.montant))), 0);
      const fraudCount = transactions.filter((t: { flag_fraude?: boolean }) => t.flag_fraude).length;

      setStats({
        totalVolume,
        avgTransaction: transactions.length > 0 ? totalVolume / transactions.length : 0,
        transactionCount: transactions.length,
        fraudRate: transactions.length > 0 ? (fraudCount / transactions.length) * 100 : 0,
      });
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-32 rounded-2xl bg-[var(--bg-card)] shimmer" />
          ))}
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <SkeletonCard />
          <SkeletonCard />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-3xl font-bold text-white flex items-center gap-3">
          <PieChart className="text-violet-400" size={32} />
          Analytiques
        </h1>
        <p className="text-white/50 mt-1">Vue d&apos;ensemble des performances</p>
      </motion.div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          {
            label: 'Volume Total',
            value: stats.totalVolume.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' }),
            icon: <DollarSign size={20} />,
            trend: '+15%',
            color: 'violet',
          },
          {
            label: 'Moyenne/Transaction',
            value: stats.avgTransaction.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' }),
            icon: <TrendingUp size={20} />,
            trend: '+8%',
            color: 'emerald',
          },
          {
            label: 'Transactions',
            value: stats.transactionCount,
            icon: <Activity size={20} />,
            trend: '+23%',
            color: 'blue',
          },
          {
            label: 'Taux de Fraude',
            value: `${stats.fraudRate.toFixed(2)}%`,
            icon: <TrendingDown size={20} />,
            trend: '-2%',
            color: 'rose',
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
            <div className="flex items-start justify-between mb-4">
              <div className={`p-2 rounded-xl bg-${stat.color}-500/10`}>
                <div className={`text-${stat.color}-400`}>{stat.icon}</div>
              </div>
              <span className={`text-xs font-medium px-2 py-1 rounded-full ${
                stat.trend.startsWith('+') ? 'bg-emerald-500/10 text-emerald-400' : 'bg-rose-500/10 text-rose-400'
              }`}>
                {stat.trend}
              </span>
            </div>
            <p className="text-2xl font-bold text-white">{stat.value}</p>
            <p className="text-sm text-white/40 mt-1">{stat.label}</p>
          </motion.div>
        ))}
      </div>

      {/* Charts Placeholder */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bento-item"
        >
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <BarChart3 size={20} className="text-violet-400" />
            Volume des transactions
          </h3>
          <div className="h-64 flex items-center justify-center bg-[var(--bg-tertiary)] rounded-xl">
            <div className="text-center">
              <BarChart3 size={48} className="mx-auto text-white/20 mb-2" />
              <p className="text-white/40">Graphique bientôt disponible</p>
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bento-item"
        >
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <PieChart size={20} className="text-violet-400" />
            Répartition par catégorie
          </h3>
          <div className="h-64 flex items-center justify-center bg-[var(--bg-tertiary)] rounded-xl">
            <div className="text-center">
              <PieChart size={48} className="mx-auto text-white/20 mb-2" />
              <p className="text-white/40">Graphique bientôt disponible</p>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Activity Feed */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="bento-item"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Activity size={20} className="text-violet-400" />
          Activité récente
        </h3>
        <div className="space-y-4">
          {[
            { time: 'Il y a 5 min', action: 'Nouvelle transaction validée', type: 'success' },
            { time: 'Il y a 15 min', action: 'Alerte fraude détectée', type: 'danger' },
            { time: 'Il y a 1h', action: 'Nouveau compte créé', type: 'info' },
            { time: 'Il y a 2h', action: 'Carte bloquée par utilisateur', type: 'warning' },
          ].map((activity, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.6 + index * 0.1 }}
              className="flex items-center gap-4 p-3 rounded-xl bg-[var(--bg-tertiary)]"
            >
              <div className={`w-2 h-2 rounded-full ${
                activity.type === 'success' ? 'bg-emerald-400' :
                activity.type === 'danger' ? 'bg-rose-400' :
                activity.type === 'warning' ? 'bg-amber-400' : 'bg-blue-400'
              }`} />
              <p className="text-white flex-1">{activity.action}</p>
              <span className="text-xs text-white/40">{activity.time}</span>
            </motion.div>
          ))}
        </div>
      </motion.div>
    </div>
  );
}


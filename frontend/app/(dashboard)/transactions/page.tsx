'use client';

import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  ArrowRightLeft, 
  Download, 
  Search, 
  ArrowUpRight, 
  ArrowDownLeft,
  Calendar,
  MapPin,
} from 'lucide-react';
import { transactionsAPI } from '@/lib/api';
import { SkeletonTable } from '@/components/ui/Skeleton';

interface Transaction {
  id: number;
  description: string;
  montant: number;
  date_transaction: string;
  statut: string;
  pays: string;
  compte_source_iban?: string;
  compte_destination_iban?: string;
  flag_fraude?: boolean;
}

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedFilter, setSelectedFilter] = useState('all');

  useEffect(() => {
    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    try {
      const response = await transactionsAPI.getAll();
      setTransactions(response.data.results || response.data || []);
    } catch (error: any) {
      console.error('Error fetching transactions:', error);
      if (error.response?.status === 429) {
        // Rate limit - afficher un message à l'utilisateur
        console.warn('Trop de requêtes. Veuillez patienter quelques instants.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleExport = async () => {
    try {
      const response = await transactionsAPI.export();
      const blob = new Blob([response.data], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'transactions.csv';
      a.click();
    } catch (error) {
      console.error('Error exporting transactions:', error);
    }
  };

  const filteredTransactions = transactions.filter(t => {
    if (searchQuery && !t.description?.toLowerCase().includes(searchQuery.toLowerCase())) {
      return false;
    }
    if (selectedFilter === 'credit' && parseFloat(String(t.montant)) < 0) return false;
    if (selectedFilter === 'debit' && parseFloat(String(t.montant)) >= 0) return false;
    if (selectedFilter === 'flagged' && !t.flag_fraude) return false;
    return true;
  });

  const getStatusBadge = (transaction: Transaction) => {
    if (transaction.flag_fraude) {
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

  const totalIn = transactions.filter(t => parseFloat(String(t.montant)) >= 0).reduce((sum, t) => sum + parseFloat(String(t.montant)), 0);
  const totalOut = transactions.filter(t => parseFloat(String(t.montant)) < 0).reduce((sum, t) => sum + Math.abs(parseFloat(String(t.montant))), 0);

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="h-24 rounded-2xl bg-[var(--bg-card)] shimmer" />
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
            <ArrowRightLeft className="text-violet-400" size={32} />
            Transactions
          </h1>
          <p className="text-white/50 mt-1">Historique de vos opérations</p>
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleExport}
          className="btn-primary flex items-center gap-2"
        >
          <Download size={18} />
          Exporter CSV
        </motion.button>
      </motion.div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[
          { label: 'Total entrées', value: totalIn, icon: <ArrowDownLeft size={20} />, color: 'emerald' },
          { label: 'Total sorties', value: totalOut, icon: <ArrowUpRight size={20} />, color: 'rose' },
          { label: 'Transactions', value: transactions.length, icon: <ArrowRightLeft size={20} />, color: 'violet' },
        ].map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="bento-item"
          >
            <div className="flex items-center gap-3">
              <div className={`w-10 h-10 rounded-xl bg-${stat.color}-500/10 flex items-center justify-center`}>
                <div className={`text-${stat.color}-400`}>{stat.icon}</div>
              </div>
              <div>
                <p className="text-2xl font-bold text-white">
                  {typeof stat.value === 'number' && stat.label !== 'Transactions'
                    ? stat.value.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })
                    : stat.value}
                </p>
                <p className="text-sm text-white/40">{stat.label}</p>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Filters */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bento-item"
      >
        <div className="flex flex-col md:flex-row md:items-center gap-4">
          {/* Search */}
          <div className="relative flex-1">
            <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
            <input
              type="text"
              placeholder="Rechercher une transaction..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="input-dark pl-10 w-full"
            />
          </div>

          {/* Filter Buttons */}
          <div className="flex items-center gap-2">
            {['all', 'credit', 'debit', 'flagged'].map((filter) => (
              <button
                key={filter}
                onClick={() => setSelectedFilter(filter)}
                className={`px-4 py-2 text-sm font-medium rounded-xl transition-all ${
                  selectedFilter === filter
                    ? 'bg-violet-500 text-white'
                    : 'bg-[var(--bg-tertiary)] text-white/50 hover:text-white'
                }`}
              >
                {filter === 'all' ? 'Tout' : filter === 'credit' ? 'Entrées' : filter === 'debit' ? 'Sorties' : 'Alertes'}
              </button>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Transactions Table */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="bento-item p-0 overflow-hidden"
      >
        <div className="overflow-x-auto">
          <table className="table-dark">
            <thead>
              <tr>
                <th>Transaction</th>
                <th>Montant</th>
                <th>Date</th>
                <th>Pays</th>
                <th>Statut</th>
              </tr>
            </thead>
            <tbody>
              <AnimatePresence>
                {filteredTransactions.map((transaction, index) => (
                  <motion.tr
                    key={transaction.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: 20 }}
                    transition={{ delay: index * 0.02 }}
                    layout
                    className="group cursor-pointer"
                  >
                    <td>
                      <div className="flex items-center gap-3">
                        <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
                          parseFloat(String(transaction.montant)) >= 0 
                            ? 'bg-emerald-500/10' 
                            : 'bg-[var(--bg-tertiary)]'
                        }`}>
                          {parseFloat(String(transaction.montant)) >= 0 ? (
                            <ArrowDownLeft size={18} className="text-emerald-400" />
                          ) : (
                            <ArrowUpRight size={18} className="text-white/40" />
                          )}
                        </div>
                        <div>
                          <p className="font-medium text-white">{transaction.description || `Transaction #${transaction.id}`}</p>
                          <p className="text-xs text-white/40">{transaction.compte_source_iban}</p>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className={`font-semibold ${
                        parseFloat(String(transaction.montant)) >= 0 ? 'text-emerald-400' : 'text-white'
                      }`}>
                        {parseFloat(String(transaction.montant)) >= 0 ? '+' : ''}
                        {parseFloat(String(transaction.montant)).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
                      </span>
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <Calendar size={14} className="text-white/30" />
                        <span className="text-white/60">
                          {new Date(transaction.date_transaction).toLocaleDateString('fr-FR')}
                        </span>
                      </div>
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <MapPin size={14} className="text-white/30" />
                        <span className="text-white/60">{transaction.pays}</span>
                      </div>
                    </td>
                    <td>{getStatusBadge(transaction)}</td>
                  </motion.tr>
                ))}
              </AnimatePresence>
            </tbody>
          </table>
        </div>

        {filteredTransactions.length === 0 && (
          <div className="text-center py-16">
            <ArrowRightLeft size={48} className="mx-auto text-white/20 mb-4" />
            <p className="text-white/50">Aucune transaction trouvée</p>
          </div>
        )}

        {/* Pagination */}
        <div className="flex items-center justify-between p-4 border-t border-[var(--border-primary)]">
          <p className="text-sm text-white/40">
            {filteredTransactions.length} transaction(s)
          </p>
          <div className="flex items-center gap-2">
            <button className="px-3 py-1.5 rounded-lg bg-[var(--bg-tertiary)] text-white/50 text-sm hover:bg-[var(--bg-card-hover)] transition-colors">
              Précédent
            </button>
            <button className="px-3 py-1.5 rounded-lg bg-violet-500 text-white text-sm">1</button>
            <button className="px-3 py-1.5 rounded-lg bg-[var(--bg-tertiary)] text-white/50 text-sm hover:bg-[var(--bg-card-hover)] transition-colors">
              Suivant
            </button>
          </div>
        </div>
      </motion.div>
    </div>
  );
}

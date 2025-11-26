'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { 
  ArrowUpRight, 
  ArrowDownLeft, 
  Plus, 
  Send, 
  Receipt, 
  TrendingUp,
  CreditCard,
  Shield,
  Sparkles,
  ChevronRight
} from 'lucide-react';
import { useAuthStore } from '@/store/authStore';
import { comptesAPI, cartesAPI, transactionsAPI } from '@/lib/api';
import AnimatedBalance from '@/components/ui/AnimatedBalance';
import BankCard from '@/components/ui/BankCard';
import TransactionList from '@/components/ui/TransactionList';
import { SkeletonDashboard } from '@/components/ui/Skeleton';

interface Account {
  id: number;
  iban: string;
  solde: number;
}

interface Card {
  id: number;
  numero: string;
  numero_masque: string;
  statut: string;
  date_expiration: string;
}

interface Transaction {
  id: number;
  description: string;
  montant: number;
  date_transaction: string;
  statut: string;
  pays: string;
}

export default function ClientDashboard() {
  const { user } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [cards, setCards] = useState<Card[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [totalBalance, setTotalBalance] = useState(0);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [accountsRes, cardsRes, transactionsRes] = await Promise.all([
        comptesAPI.getAll(),
        cartesAPI.getAll(),
        transactionsAPI.getAll(),
      ]);

      setAccounts(accountsRes.data.results || accountsRes.data || []);
      setCards(cardsRes.data.results || cardsRes.data || []);
      setTransactions(transactionsRes.data.results || transactionsRes.data || []);

      const total = (accountsRes.data.results || accountsRes.data || []).reduce(
        (sum: number, acc: Account) => sum + parseFloat(String(acc.solde)),
        0
      );
      setTotalBalance(total);
    } catch (error: any) {
      console.error('Error fetching data:', error);
      if (error.response?.status === 429) {
        console.warn('Trop de requêtes. Veuillez patienter quelques instants.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return <SkeletonDashboard />;
  }

  const formattedTransactions = transactions.map((t) => ({
    id: t.id,
    description: t.description || 'Transaction',
    amount: parseFloat(String(t.montant)),
    date: t.date_transaction,
    type: parseFloat(String(t.montant)) >= 0 ? 'credit' as const : 'debit' as const,
    status: t.statut === 'fraude' ? 'flagged' as const : t.statut === 'en_attente' ? 'pending' as const : 'completed' as const,
    category: 'default',
  }));

  const quickActions = [
    { icon: <Send size={20} />, label: 'Envoyer', color: 'from-violet-500 to-purple-500' },
    { icon: <ArrowDownLeft size={20} />, label: 'Recevoir', color: 'from-emerald-500 to-teal-500' },
    { icon: <Plus size={20} />, label: 'Ajouter', color: 'from-blue-500 to-cyan-500' },
    { icon: <Receipt size={20} />, label: 'Factures', color: 'from-orange-500 to-amber-500' },
  ];

  return (
    <div className="space-y-8">
      {/* Welcome Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col md:flex-row md:items-center md:justify-between gap-4"
      >
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-white">
            Bonjour, {user?.first_name || user?.username} 👋
          </h1>
          <p className="text-white/50 mt-1">
            Voici un aperçu de vos finances
          </p>
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="btn-primary flex items-center gap-2 self-start"
        >
          <Sparkles size={18} />
          Nouvelles offres
        </motion.button>
      </motion.div>

      {/* Main Balance Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="relative overflow-hidden rounded-3xl p-8 md:p-10"
        style={{
          background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 50%, rgba(167, 139, 250, 0.05) 100%)',
          border: '1px solid rgba(139, 92, 246, 0.2)',
        }}
      >
        {/* Background Elements */}
        <div className="absolute top-0 right-0 w-80 h-80 rounded-full opacity-20 blur-3xl" style={{ background: 'var(--accent-primary)' }} />
        <div className="absolute bottom-0 left-0 w-60 h-60 rounded-full opacity-10 blur-3xl" style={{ background: 'var(--accent-secondary)' }} />

        <div className="relative z-10">
          <AnimatedBalance
            amount={totalBalance}
            label="Solde total"
            trend={2.5}
            size="xl"
          />

          {/* Quick Actions */}
          <div className="flex flex-wrap gap-3 mt-8">
            {quickActions.map((action, index) => (
              <motion.button
                key={action.label}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 + index * 0.05 }}
                whileHover={{ scale: 1.05, y: -2 }}
                whileTap={{ scale: 0.95 }}
                className={`flex items-center gap-2 px-5 py-3 rounded-full bg-gradient-to-r ${action.color} text-white font-medium shadow-lg`}
                style={{ boxShadow: `0 10px 30px -10px ${action.color.includes('violet') ? 'rgba(139, 92, 246, 0.4)' : action.color.includes('emerald') ? 'rgba(16, 185, 129, 0.4)' : action.color.includes('blue') ? 'rgba(59, 130, 246, 0.4)' : 'rgba(249, 115, 22, 0.4)'}` }}
              >
                {action.icon}
                {action.label}
              </motion.button>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Bento Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Cards Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="lg:col-span-2 bento-item"
        >
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-violet-500/10">
                <CreditCard size={20} className="text-violet-400" />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-white">Mes Cartes</h3>
                <p className="text-sm text-white/40">{cards.length} carte(s) active(s)</p>
              </div>
            </div>
            <motion.button
              whileHover={{ x: 4 }}
              className="text-sm text-violet-400 flex items-center gap-1"
            >
              Voir tout <ChevronRight size={16} />
            </motion.button>
          </div>

          <div className="flex justify-center">
            {cards.length > 0 ? (
              <BankCard
                cardNumber={cards[0].numero_masque}
                holderName={user?.first_name && user?.last_name ? `${user.first_name} ${user.last_name}` : user?.username || 'Client'}
                expiryDate={cards[0].date_expiration}
                balance={accounts[0]?.solde}
                status={cards[0].statut === 'bloquee' ? 'blocked' : 'active'}
                variant="premium"
              />
            ) : (
              <div className="text-center py-12">
                <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-[var(--bg-tertiary)] flex items-center justify-center">
                  <CreditCard size={24} className="text-white/30" />
                </div>
                <p className="text-white/50">Aucune carte disponible</p>
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  className="mt-4 btn-primary text-sm"
                >
                  Commander une carte
                </motion.button>
              </div>
            )}
          </div>
        </motion.div>

        {/* Stats Cards */}
        <div className="space-y-6">
          {/* Income */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bento-item"
          >
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 rounded-xl bg-emerald-500/10">
                <ArrowDownLeft size={20} className="text-emerald-400" />
              </div>
              <span className="text-sm text-white/50">Revenus ce mois</span>
            </div>
            <p className="text-2xl font-bold text-emerald-400">
              +{(12500).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
            </p>
            <div className="flex items-center gap-2 mt-2">
              <TrendingUp size={14} className="text-emerald-400" />
              <span className="text-xs text-emerald-400">+12% vs mois dernier</span>
            </div>
          </motion.div>

          {/* Expenses */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="bento-item"
          >
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 rounded-xl bg-rose-500/10">
                <ArrowUpRight size={20} className="text-rose-400" />
              </div>
              <span className="text-sm text-white/50">Dépenses ce mois</span>
            </div>
            <p className="text-2xl font-bold text-white">
              -{(8340).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
            </p>
            <div className="flex items-center gap-2 mt-2">
              <TrendingUp size={14} className="text-rose-400 rotate-180" />
              <span className="text-xs text-rose-400">-5% vs mois dernier</span>
            </div>
          </motion.div>

          {/* Security */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            className="bento-item bg-gradient-to-br from-emerald-500/10 to-teal-500/10 border-emerald-500/20"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-emerald-500/20">
                <Shield size={20} className="text-emerald-400" />
              </div>
              <div>
                <p className="font-medium text-white">Compte sécurisé</p>
                <p className="text-xs text-white/40">Protection 3D Secure activée</p>
              </div>
            </div>
          </motion.div>
        </div>
      </div>

      {/* Recent Transactions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="bento-item"
      >
        <TransactionList
          transactions={formattedTransactions}
          maxItems={5}
        />
      </motion.div>
    </div>
  );
}


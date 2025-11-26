'use client';

import { motion, AnimatePresence } from 'framer-motion';
import { ArrowUpRight, ArrowDownLeft, ShoppingBag, Coffee, Home, Car, Smartphone, Zap, MoreHorizontal } from 'lucide-react';

interface Transaction {
  id: number;
  description: string;
  amount: number;
  date: string;
  type: 'credit' | 'debit';
  category?: string;
  status?: 'completed' | 'pending' | 'flagged';
  merchant?: string;
}

interface TransactionListProps {
  transactions: Transaction[];
  showHeader?: boolean;
  maxItems?: number;
  onTransactionClick?: (transaction: Transaction) => void;
}

const categoryIcons: Record<string, React.ReactNode> = {
  shopping: <ShoppingBag size={18} />,
  food: <Coffee size={18} />,
  housing: <Home size={18} />,
  transport: <Car size={18} />,
  tech: <Smartphone size={18} />,
  utilities: <Zap size={18} />,
  default: <MoreHorizontal size={18} />,
};

const categoryColors: Record<string, string> = {
  shopping: 'from-pink-500 to-rose-500',
  food: 'from-orange-500 to-amber-500',
  housing: 'from-blue-500 to-cyan-500',
  transport: 'from-green-500 to-emerald-500',
  tech: 'from-purple-500 to-violet-500',
  utilities: 'from-yellow-500 to-orange-500',
  default: 'from-gray-500 to-gray-600',
};

function formatDate(dateString: string): string {
  const date = new Date(dateString);
  const now = new Date();
  const diffTime = now.getTime() - date.getTime();
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24));

  if (diffDays === 0) return "Aujourd'hui";
  if (diffDays === 1) return 'Hier';
  if (diffDays < 7) return `Il y a ${diffDays} jours`;
  
  return date.toLocaleDateString('fr-FR', {
    day: 'numeric',
    month: 'short',
  });
}

function groupTransactionsByDate(transactions: Transaction[]) {
  const groups: Record<string, Transaction[]> = {};
  
  transactions.forEach((transaction) => {
    const dateKey = formatDate(transaction.date);
    if (!groups[dateKey]) {
      groups[dateKey] = [];
    }
    groups[dateKey].push(transaction);
  });
  
  return groups;
}

export default function TransactionList({
  transactions,
  showHeader = true,
  maxItems,
  onTransactionClick,
}: TransactionListProps) {
  const displayedTransactions = maxItems ? transactions.slice(0, maxItems) : transactions;
  const groupedTransactions = groupTransactionsByDate(displayedTransactions);

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.05,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        type: 'spring',
        stiffness: 300,
        damping: 24,
      },
    },
  };

  return (
    <div className="space-y-4">
      {showHeader && (
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-white">Transactions récentes</h3>
          <button className="text-sm text-violet-400 hover:text-violet-300 transition-colors">
            Voir tout
          </button>
        </div>
      )}

      <AnimatePresence mode="popLayout">
        {Object.entries(groupedTransactions).map(([date, txns]) => (
          <motion.div
            key={date}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            {/* Date Header */}
            <div className="sticky top-0 z-10 py-2 bg-[var(--bg-primary)]/80 backdrop-blur-sm">
              <span className="text-xs font-medium text-white/40 uppercase tracking-wider">
                {date}
              </span>
            </div>

            {/* Transactions */}
            <motion.div
              variants={containerVariants}
              initial="hidden"
              animate="visible"
              className="space-y-2"
            >
              {txns.map((transaction) => (
                <motion.div
                  key={transaction.id}
                  variants={itemVariants}
                  layout
                  whileHover={{ scale: 1.01, x: 4 }}
                  whileTap={{ scale: 0.99 }}
                  onClick={() => onTransactionClick?.(transaction)}
                  className="group relative flex items-center gap-4 p-4 rounded-2xl bg-[var(--bg-card)] border border-[var(--border-primary)] hover:border-[var(--border-glow)] transition-all cursor-pointer overflow-hidden"
                >
                  {/* Hover Glow */}
                  <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none">
                    <div className="absolute inset-0 bg-gradient-to-r from-violet-500/5 to-transparent" />
                  </div>

                  {/* Icon */}
                  <div 
                    className={`relative z-10 flex items-center justify-center w-12 h-12 rounded-xl bg-gradient-to-br ${
                      categoryColors[transaction.category || 'default']
                    }`}
                  >
                    {categoryIcons[transaction.category || 'default']}
                  </div>

                  {/* Details */}
                  <div className="relative z-10 flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="font-medium text-white truncate">
                        {transaction.description}
                      </span>
                      {transaction.status === 'flagged' && (
                        <span className="px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded-full bg-red-500/20 text-red-400 border border-red-500/30">
                          Fraude
                        </span>
                      )}
                      {transaction.status === 'pending' && (
                        <span className="px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded-full bg-amber-500/20 text-amber-400 border border-amber-500/30">
                          En attente
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-2 mt-0.5">
                      <span className="text-sm text-white/40">
                        {transaction.merchant || 'Virement'}
                      </span>
                      <span className="text-white/20">•</span>
                      <span className="text-sm text-white/40">
                        {new Date(transaction.date).toLocaleTimeString('fr-FR', {
                          hour: '2-digit',
                          minute: '2-digit',
                        })}
                      </span>
                    </div>
                  </div>

                  {/* Amount */}
                  <div className="relative z-10 flex items-center gap-2">
                    <span 
                      className={`text-lg font-semibold ${
                        transaction.type === 'credit' 
                          ? 'text-emerald-400' 
                          : 'text-white'
                      }`}
                    >
                      {transaction.type === 'credit' ? '+' : '-'}
                      {Math.abs(transaction.amount).toLocaleString('fr-FR', {
                        style: 'currency',
                        currency: 'EUR',
                      })}
                    </span>
                    <div 
                      className={`p-1.5 rounded-lg ${
                        transaction.type === 'credit'
                          ? 'bg-emerald-500/10'
                          : 'bg-white/5'
                      }`}
                    >
                      {transaction.type === 'credit' ? (
                        <ArrowDownLeft size={16} className="text-emerald-400" />
                      ) : (
                        <ArrowUpRight size={16} className="text-white/40" />
                      )}
                    </div>
                  </div>
                </motion.div>
              ))}
            </motion.div>
          </motion.div>
        ))}
      </AnimatePresence>

      {transactions.length === 0 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="text-center py-12"
        >
          <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-[var(--bg-tertiary)] flex items-center justify-center">
            <ShoppingBag size={24} className="text-white/30" />
          </div>
          <p className="text-white/50">Aucune transaction</p>
        </motion.div>
      )}
    </div>
  );
}


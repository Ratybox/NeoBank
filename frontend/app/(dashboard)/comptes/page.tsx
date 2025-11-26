'use client';

import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Wallet, Plus, Copy, Check, Eye, EyeOff, TrendingUp, ArrowRightLeft } from 'lucide-react';
import { comptesAPI } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';
import { SkeletonCard } from '@/components/ui/Skeleton';

interface Compte {
  id: number;
  iban: string;
  solde: number;
  date_creation: string;
  proprietaire_username?: string;
}

export default function ComptesPage() {
  const { user } = useAuthStore();
  const [comptes, setComptes] = useState<Compte[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [copiedId, setCopiedId] = useState<number | null>(null);
  const [hiddenBalances, setHiddenBalances] = useState<Set<number>>(new Set());

  useEffect(() => {
    fetchComptes();
  }, []);

  const fetchComptes = async () => {
    try {
      const response = await comptesAPI.getAll();
      setComptes(response.data.results || response.data || []);
    } catch (error: any) {
      console.error('Error fetching comptes:', error);
      if (error.response?.status === 429) {
        // Rate limit - afficher un message à l'utilisateur
        console.warn('Trop de requêtes. Veuillez patienter quelques instants.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const copyIban = (id: number, iban: string) => {
    navigator.clipboard.writeText(iban);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const toggleBalance = (id: number) => {
    setHiddenBalances(prev => {
      const newSet = new Set(prev);
      if (newSet.has(id)) {
        newSet.delete(id);
      } else {
        newSet.add(id);
      }
      return newSet;
    });
  };

  const totalBalance = comptes.reduce((sum, compte) => sum + parseFloat(String(compte.solde)), 0);

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="h-40 rounded-3xl bg-[var(--bg-card)] shimmer" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(3)].map((_, i) => (
            <SkeletonCard key={i} />
          ))}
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
        className="flex flex-col md:flex-row md:items-center md:justify-between gap-4"
      >
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <Wallet className="text-violet-400" size={32} />
            Mes Comptes
          </h1>
          <p className="text-white/50 mt-1">Gérez vos comptes bancaires</p>
        </div>
        {user?.user_type === 'admin' && (
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="btn-primary flex items-center gap-2"
          >
            <Plus size={18} />
            Nouveau compte
          </motion.button>
        )}
      </motion.div>

      {/* Total Balance Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="relative overflow-hidden rounded-3xl p-8"
        style={{
          background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 50%, rgba(167, 139, 250, 0.05) 100%)',
          border: '1px solid rgba(139, 92, 246, 0.2)',
        }}
      >
        <div className="absolute top-0 right-0 w-60 h-60 rounded-full opacity-20 blur-3xl" style={{ background: 'var(--accent-primary)' }} />
        
        <div className="relative z-10">
          <p className="text-sm text-white/50 uppercase tracking-wider mb-2">Solde total</p>
          <p className="text-4xl md:text-5xl font-bold text-white mb-4">
            {totalBalance.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
          </p>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 text-sm">
              <TrendingUp size={14} />
              <span>+2.5% ce mois</span>
            </div>
            <span className="text-white/40 text-sm">{comptes.length} compte(s)</span>
          </div>
        </div>
      </motion.div>

      {/* Accounts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <AnimatePresence>
          {comptes.map((compte, index) => (
            <motion.div
              key={compte.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9 }}
              transition={{ delay: index * 0.1 }}
              whileHover={{ y: -4 }}
              className="bento-item card-shine group"
            >
              {/* Account Header */}
              <div className="flex items-center justify-between mb-6">
                <div className="w-12 h-12 rounded-xl flex items-center justify-center" style={{ background: 'var(--gradient-primary)' }}>
                  <Wallet size={24} className="text-white" />
                </div>
                <div className="flex items-center gap-2">
                  <motion.button
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                    onClick={() => toggleBalance(compte.id)}
                    className="p-2 rounded-lg bg-white/5 text-white/40 hover:bg-white/10 transition-colors"
                  >
                    {hiddenBalances.has(compte.id) ? <EyeOff size={16} /> : <Eye size={16} />}
                  </motion.button>
                </div>
              </div>

              {/* Balance */}
              <div className="mb-4">
                <p className="text-xs text-white/40 uppercase tracking-wider mb-1">Solde disponible</p>
                <p className={`text-2xl font-bold text-white ${hiddenBalances.has(compte.id) ? 'blur-md select-none' : ''}`}>
                  {parseFloat(String(compte.solde)).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
                </p>
              </div>

              {/* IBAN */}
              <div className="p-3 rounded-xl bg-[var(--bg-tertiary)] mb-4">
                <p className="text-xs text-white/40 uppercase tracking-wider mb-1">IBAN</p>
                <div className="flex items-center justify-between">
                  <p className="text-sm text-white font-mono">{compte.iban}</p>
                  <motion.button
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                    onClick={() => copyIban(compte.id, compte.iban)}
                    className="p-1.5 rounded-lg hover:bg-white/10 transition-colors"
                  >
                    {copiedId === compte.id ? (
                      <Check size={14} className="text-emerald-400" />
                    ) : (
                      <Copy size={14} className="text-white/40" />
                    )}
                  </motion.button>
                </div>
              </div>

              {/* Actions */}
              <div className="flex gap-2">
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  className="flex-1 btn-glass flex items-center justify-center gap-2 py-2 text-sm"
                >
                  <ArrowRightLeft size={14} />
                  Virement
                </motion.button>
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  className="flex-1 btn-glass flex items-center justify-center gap-2 py-2 text-sm"
                >
                  <Eye size={14} />
                  Détails
                </motion.button>
              </div>

              {/* Created Date */}
              <p className="text-xs text-white/30 text-center mt-4">
                Créé le {new Date(compte.date_creation).toLocaleDateString('fr-FR')}
              </p>
            </motion.div>
          ))}
        </AnimatePresence>

        {comptes.length === 0 && (
          <div className="col-span-full text-center py-16">
            <Wallet size={64} className="mx-auto text-white/20 mb-4" />
            <h3 className="text-xl font-semibold text-white mb-2">Aucun compte</h3>
            <p className="text-white/50 mb-6">Vous n&apos;avez pas encore de compte bancaire</p>
            {user?.user_type === 'admin' && (
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="btn-primary"
              >
                <Plus size={18} className="mr-2" />
                Créer un compte
              </motion.button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

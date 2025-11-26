'use client';

import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { CreditCard, Plus, Lock, Unlock, Settings, AlertTriangle } from 'lucide-react';
import { cartesAPI } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';
import BankCard from '@/components/ui/BankCard';
import { SkeletonCard } from '@/components/ui/Skeleton';

interface Carte {
  id: number;
  numero: string;
  numero_masque: string;
  statut: string;
  limite_journaliere: number;
  limite_mensuelle: number;
  date_creation: string;
  date_expiration: string;
  compte_iban?: string;
}

export default function CartesPage() {
  const { user } = useAuthStore();
  const [cartes, setCartes] = useState<Carte[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchCartes();
  }, []);

  const fetchCartes = async () => {
    try {
      const response = await cartesAPI.getAll();
      setCartes(response.data.results || response.data || []);
    } catch (error: any) {
      console.error('Error fetching cartes:', error);
      if (error.response?.status === 429) {
        console.warn('Trop de requêtes. Veuillez patienter quelques instants.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleBlockCard = async (id: number) => {
    try {
      await cartesAPI.block(id);
      fetchCartes();
    } catch (error) {
      console.error('Error blocking card:', error);
    }
  };

  const handleUnblockCard = async (id: number) => {
    try {
      await cartesAPI.unblock(id);
      fetchCartes();
    } catch (error) {
      console.error('Error unblocking card:', error);
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex justify-center">
          <div className="w-full max-w-[420px] aspect-[1.586/1] rounded-3xl bg-[var(--bg-card)] shimmer" />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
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
            <CreditCard className="text-violet-400" size={32} />
            Mes Cartes
          </h1>
          <p className="text-white/50 mt-1">Gérez vos cartes bancaires</p>
        </div>
        {(user?.user_type === 'admin' || user?.user_type === 'banquier') && (
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="btn-primary flex items-center gap-2"
          >
            <Plus size={18} />
            Nouvelle carte
          </motion.button>
        )}
      </motion.div>

      {/* Main Card Display */}
      {cartes.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="flex justify-center"
        >
          <BankCard
            cardNumber={cartes[0].numero_masque}
            holderName={user?.first_name && user?.last_name ? `${user.first_name} ${user.last_name}` : user?.username || 'Client'}
            expiryDate={cartes[0].date_expiration}
            status={cartes[0].statut === 'bloquee' ? 'blocked' : 'active'}
            variant="premium"
          />
        </motion.div>
      )}

      {/* Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <AnimatePresence>
          {cartes.map((carte, index) => (
            <motion.div
              key={carte.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9 }}
              transition={{ delay: index * 0.1 }}
              whileHover={{ y: -4 }}
              className="bento-item"
            >
              {/* Card Header */}
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div 
                    className={`w-10 h-10 rounded-xl flex items-center justify-center ${
                      carte.statut === 'bloquee' ? 'bg-rose-500/10' : 'bg-emerald-500/10'
                    }`}
                  >
                    <CreditCard 
                      size={20} 
                      className={carte.statut === 'bloquee' ? 'text-rose-400' : 'text-emerald-400'} 
                    />
                  </div>
                  <div>
                    <p className="font-medium text-white">Carte {carte.id}</p>
                    <p className="text-xs text-white/40">{carte.numero_masque}</p>
                  </div>
                </div>
                <span className={`badge ${carte.statut === 'bloquee' ? 'badge-danger' : 'badge-success'}`}>
                  {carte.statut === 'bloquee' ? 'Bloquée' : 'Active'}
                </span>
              </div>

              {/* Limits */}
              <div className="space-y-3 mb-4">
                <div>
                  <div className="flex items-center justify-between text-sm mb-1">
                    <span className="text-white/40">Limite journalière</span>
                    <span className="text-white font-medium">
                      {parseFloat(String(carte.limite_journaliere)).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
                    </span>
                  </div>
                  <div className="progress-bar">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: '30%' }}
                      transition={{ duration: 1, ease: 'easeOut' }}
                      className="progress-bar-fill"
                    />
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between text-sm mb-1">
                    <span className="text-white/40">Limite mensuelle</span>
                    <span className="text-white font-medium">
                      {parseFloat(String(carte.limite_mensuelle)).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
                    </span>
                  </div>
                  <div className="progress-bar">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: '45%' }}
                      transition={{ duration: 1, ease: 'easeOut', delay: 0.2 }}
                      className="progress-bar-fill"
                    />
                  </div>
                </div>
              </div>

              {/* Expiry */}
              <div className="p-3 rounded-xl bg-[var(--bg-tertiary)] mb-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-white/40 uppercase tracking-wider">Expire le</span>
                  <span className="text-sm text-white font-medium">{carte.date_expiration}</span>
                </div>
              </div>

              {/* Actions */}
              <div className="flex gap-2">
                {carte.statut === 'bloquee' ? (
                  <motion.button
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => handleUnblockCard(carte.id)}
                    className="flex-1 btn-glass flex items-center justify-center gap-2 py-2 text-sm text-emerald-400"
                  >
                    <Unlock size={14} />
                    Débloquer
                  </motion.button>
                ) : (
                  <motion.button
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => handleBlockCard(carte.id)}
                    className="flex-1 btn-glass flex items-center justify-center gap-2 py-2 text-sm text-rose-400"
                  >
                    <Lock size={14} />
                    Bloquer
                  </motion.button>
                )}
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  className="flex-1 btn-glass flex items-center justify-center gap-2 py-2 text-sm"
                >
                  <Settings size={14} />
                  Paramètres
                </motion.button>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {cartes.length === 0 && (
          <div className="col-span-full text-center py-16">
            <CreditCard size={64} className="mx-auto text-white/20 mb-4" />
            <h3 className="text-xl font-semibold text-white mb-2">Aucune carte</h3>
            <p className="text-white/50 mb-6">Vous n&apos;avez pas encore de carte bancaire</p>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="btn-primary"
            >
              <Plus size={18} className="mr-2" />
              Commander une carte
            </motion.button>
          </div>
        )}
      </div>

      {/* Security Notice */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="bento-item bg-gradient-to-br from-amber-500/10 to-orange-500/10 border-amber-500/20"
      >
        <div className="flex items-start gap-4">
          <div className="w-10 h-10 rounded-xl bg-amber-500/20 flex items-center justify-center flex-shrink-0">
            <AlertTriangle size={20} className="text-amber-400" />
          </div>
          <div>
            <h3 className="font-semibold text-white mb-1">Sécurité de vos cartes</h3>
            <p className="text-sm text-white/50">
              En cas de perte ou de vol de votre carte, bloquez-la immédiatement depuis cette page ou contactez notre service client au 0800 123 456.
            </p>
          </div>
        </div>
      </motion.div>
    </div>
  );
}

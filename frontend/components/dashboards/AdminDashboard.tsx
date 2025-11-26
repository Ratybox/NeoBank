'use client';

import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Users,
  CreditCard,
  Wallet,
  ArrowRightLeft,
  Plus,
  Settings,
  Shield,
  TrendingUp,
  Activity,
  Database,
  Server,
  Cpu,
  Edit,
  Trash2,
  Eye,
  MoreHorizontal,
  Search,
  Filter,
  Download,
  UserPlus,
  ChevronDown
} from 'lucide-react';
import { useAuthStore } from '@/store/authStore';
import { usersAPI, comptesAPI, cartesAPI, transactionsAPI } from '@/lib/api';
import { SkeletonTable } from '@/components/ui/Skeleton';

interface User {
  id: number;
  username: string;
  email: string;
  user_type: string;
  is_active: boolean;
  date_joined: string;
  first_name?: string;
  last_name?: string;
}

interface Stats {
  totalUsers: number;
  totalAccounts: number;
  totalCards: number;
  totalTransactions: number;
  activeUsers: number;
  systemHealth: number;
}

export default function AdminDashboard() {
  const { user: currentUser } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);
  const [users, setUsers] = useState<User[]>([]);
  const [stats, setStats] = useState<Stats>({
    totalUsers: 0,
    totalAccounts: 0,
    totalCards: 0,
    totalTransactions: 0,
    activeUsers: 0,
    systemHealth: 98.5,
  });
  const [selectedTab, setSelectedTab] = useState<'users' | 'accounts' | 'cards'>('users');
  const [searchQuery, setSearchQuery] = useState('');
  const [showCreateModal, setShowCreateModal] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [usersRes, accountsRes, cardsRes, transactionsRes] = await Promise.all([
        usersAPI.getAll(),
        comptesAPI.getAll(),
        cartesAPI.getAll(),
        transactionsAPI.getAll(),
      ]);

      const usersList = usersRes.data.results || usersRes.data || [];
      const accountsList = accountsRes.data.results || accountsRes.data || [];
      const cardsList = cardsRes.data.results || cardsRes.data || [];
      const transactionsList = transactionsRes.data.results || transactionsRes.data || [];

      setUsers(usersList);
      setStats({
        totalUsers: usersList.length,
        totalAccounts: accountsList.length,
        totalCards: cardsList.length,
        totalTransactions: transactionsList.length,
        activeUsers: usersList.filter((u: User) => u.is_active).length,
        systemHealth: 98.5,
      });
    } catch (error: any) {
      console.error('Error fetching data:', error);
      if (error.response?.status === 429) {
        console.warn('Trop de requêtes. Veuillez patienter quelques instants.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteUser = async (id: number) => {
    if (!confirm('Êtes-vous sûr de vouloir supprimer cet utilisateur ?')) return;
    try {
      await usersAPI.delete(id);
      fetchData();
    } catch (error) {
      console.error('Error deleting user:', error);
    }
  };

  const filteredUsers = users.filter(user => 
    user.username.toLowerCase().includes(searchQuery.toLowerCase()) ||
    user.email.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const getRoleBadge = (role: string) => {
    const badges: Record<string, string> = {
      admin: 'badge-purple',
      banquier: 'badge-info',
      client: 'badge-success',
    };
    return badges[role] || 'badge-info';
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-28 rounded-2xl bg-[var(--bg-card)] shimmer" />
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
            <Shield className="text-violet-400" size={32} />
            Admin Console
          </h1>
          <p className="text-white/50 mt-1">
            Gestion complète du système bancaire
          </p>
        </div>
        <div className="flex items-center gap-3">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setShowCreateModal(true)}
            className="btn-primary flex items-center gap-2"
          >
            <UserPlus size={18} />
            Nouvel utilisateur
          </motion.button>
        </div>
      </motion.div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {[
          { label: 'Utilisateurs', value: stats.totalUsers, icon: <Users size={18} />, color: 'violet' },
          { label: 'Actifs', value: stats.activeUsers, icon: <Activity size={18} />, color: 'emerald' },
          { label: 'Comptes', value: stats.totalAccounts, icon: <Wallet size={18} />, color: 'blue' },
          { label: 'Cartes', value: stats.totalCards, icon: <CreditCard size={18} />, color: 'amber' },
          { label: 'Transactions', value: stats.totalTransactions, icon: <ArrowRightLeft size={18} />, color: 'cyan' },
          { label: 'Système', value: `${stats.systemHealth}%`, icon: <Server size={18} />, color: 'emerald' },
        ].map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05 }}
            whileHover={{ y: -2, scale: 1.02 }}
            className="bento-item p-4"
          >
            <div className={`w-8 h-8 rounded-lg bg-${stat.color}-500/10 flex items-center justify-center mb-3`}>
              <div className={`text-${stat.color}-400`}>{stat.icon}</div>
            </div>
            <p className="text-xl font-bold text-white">{stat.value}</p>
            <p className="text-xs text-white/40">{stat.label}</p>
          </motion.div>
        ))}
      </div>

      {/* System Health */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bento-item"
      >
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-white flex items-center gap-2">
            <Cpu size={20} className="text-violet-400" />
            Santé du Système
          </h3>
          <span className="badge badge-success">Opérationnel</span>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[
            { label: 'CPU', value: 23, color: 'emerald' },
            { label: 'Mémoire', value: 67, color: 'blue' },
            { label: 'Stockage', value: 45, color: 'violet' },
            { label: 'Réseau', value: 12, color: 'cyan' },
          ].map((metric) => (
            <div key={metric.label} className="p-4 rounded-xl bg-[var(--bg-tertiary)]">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-white/50">{metric.label}</span>
                <span className="text-sm font-medium text-white">{metric.value}%</span>
              </div>
              <div className="progress-bar">
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: `${metric.value}%` }}
                  transition={{ duration: 1, ease: 'easeOut' }}
                  className={`progress-bar-fill bg-${metric.color}-500`}
                  style={{ background: `linear-gradient(90deg, var(--accent-primary), var(--accent-secondary))` }}
                />
              </div>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Users Management */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="bento-item p-0 overflow-hidden"
      >
        {/* Tabs & Search */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-4 border-b border-[var(--border-primary)]">
          <div className="flex items-center gap-1 p-1 rounded-xl bg-[var(--bg-tertiary)]">
            {[
              { id: 'users', label: 'Utilisateurs', icon: <Users size={16} /> },
              { id: 'accounts', label: 'Comptes', icon: <Wallet size={16} /> },
              { id: 'cards', label: 'Cartes', icon: <CreditCard size={16} /> },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setSelectedTab(tab.id as any)}
                className={`flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-lg transition-all ${
                  selectedTab === tab.id
                    ? 'bg-violet-500 text-white'
                    : 'text-white/50 hover:text-white'
                }`}
              >
                {tab.icon}
                {tab.label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-3">
            <div className="relative">
              <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
              <input
                type="text"
                placeholder="Rechercher..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="input-dark pl-10 w-64"
              />
            </div>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              className="btn-glass flex items-center gap-2"
            >
              <Download size={16} />
              Export
            </motion.button>
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="table-dark">
            <thead>
              <tr>
                <th>Utilisateur</th>
                <th>Email</th>
                <th>Rôle</th>
                <th>Statut</th>
                <th>Inscrit le</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <AnimatePresence>
                {filteredUsers.map((user, index) => (
                  <motion.tr
                    key={user.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: 20 }}
                    transition={{ delay: index * 0.03 }}
                    layout
                  >
                    <td>
                      <div className="flex items-center gap-3">
                        <div 
                          className="w-10 h-10 rounded-xl flex items-center justify-center text-white font-semibold"
                          style={{ background: 'var(--gradient-primary)' }}
                        >
                          {user.first_name?.[0] || user.username[0].toUpperCase()}
                        </div>
                        <div>
                          <p className="font-medium text-white">
                            {user.first_name && user.last_name 
                              ? `${user.first_name} ${user.last_name}` 
                              : user.username}
                          </p>
                          <p className="text-xs text-white/40">@{user.username}</p>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className="text-white/60">{user.email}</span>
                    </td>
                    <td>
                      <span className={`badge ${getRoleBadge(user.user_type)}`}>
                        {user.user_type}
                      </span>
                    </td>
                    <td>
                      <span className={`badge ${user.is_active ? 'badge-success' : 'badge-danger'}`}>
                        {user.is_active ? 'Actif' : 'Inactif'}
                      </span>
                    </td>
                    <td>
                      <span className="text-white/60">
                        {new Date(user.date_joined).toLocaleDateString('fr-FR')}
                      </span>
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <motion.button
                          whileHover={{ scale: 1.1 }}
                          whileTap={{ scale: 0.9 }}
                          className="p-2 rounded-lg bg-white/5 text-white/40 hover:bg-white/10 transition-colors"
                        >
                          <Eye size={16} />
                        </motion.button>
                        <motion.button
                          whileHover={{ scale: 1.1 }}
                          whileTap={{ scale: 0.9 }}
                          className="p-2 rounded-lg bg-blue-500/10 text-blue-400 hover:bg-blue-500/20 transition-colors"
                        >
                          <Edit size={16} />
                        </motion.button>
                        {user.id !== currentUser?.id && (
                          <motion.button
                            whileHover={{ scale: 1.1 }}
                            whileTap={{ scale: 0.9 }}
                            onClick={() => handleDeleteUser(user.id)}
                            className="p-2 rounded-lg bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition-colors"
                          >
                            <Trash2 size={16} />
                          </motion.button>
                        )}
                      </div>
                    </td>
                  </motion.tr>
                ))}
              </AnimatePresence>
            </tbody>
          </table>
        </div>

        {filteredUsers.length === 0 && (
          <div className="text-center py-12">
            <Users size={48} className="mx-auto text-white/20 mb-4" />
            <p className="text-white/50">Aucun utilisateur trouvé</p>
          </div>
        )}

        {/* Pagination */}
        <div className="flex items-center justify-between p-4 border-t border-[var(--border-primary)]">
          <p className="text-sm text-white/40">
            Affichage de {filteredUsers.length} sur {users.length} utilisateurs
          </p>
          <div className="flex items-center gap-2">
            <button className="px-3 py-1.5 rounded-lg bg-[var(--bg-tertiary)] text-white/50 text-sm hover:bg-[var(--bg-card-hover)] transition-colors">
              Précédent
            </button>
            <button className="px-3 py-1.5 rounded-lg bg-violet-500 text-white text-sm">
              1
            </button>
            <button className="px-3 py-1.5 rounded-lg bg-[var(--bg-tertiary)] text-white/50 text-sm hover:bg-[var(--bg-card-hover)] transition-colors">
              2
            </button>
            <button className="px-3 py-1.5 rounded-lg bg-[var(--bg-tertiary)] text-white/50 text-sm hover:bg-[var(--bg-card-hover)] transition-colors">
              Suivant
            </button>
          </div>
        </div>
      </motion.div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[
          { 
            title: 'Créer un compte bancaire',
            description: 'Ouvrir un nouveau compte pour un client',
            icon: <Wallet size={24} />,
            color: 'blue'
          },
          { 
            title: 'Émettre une carte',
            description: 'Commander une nouvelle carte bancaire',
            icon: <CreditCard size={24} />,
            color: 'amber'
          },
          { 
            title: 'Paramètres système',
            description: 'Configurer les options du système',
            icon: <Settings size={24} />,
            color: 'violet'
          },
        ].map((action, index) => (
          <motion.button
            key={action.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 + index * 0.1 }}
            whileHover={{ y: -4, scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="bento-item text-left group"
          >
            <div className={`w-12 h-12 rounded-xl bg-${action.color}-500/10 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
              <div className={`text-${action.color}-400`}>{action.icon}</div>
            </div>
            <h3 className="font-semibold text-white mb-1">{action.title}</h3>
            <p className="text-sm text-white/40">{action.description}</p>
          </motion.button>
        ))}
      </div>
    </div>
  );
}


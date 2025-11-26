'use client';

import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { motion } from 'framer-motion';
import { User, Mail, Phone, Lock, Save, X, Shield, Bell, Palette, Globe } from 'lucide-react';
import { usersAPI, authAPI } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';

interface ProfileForm {
  first_name: string;
  last_name: string;
  email: string;
  phone: string;
}

interface PasswordForm {
  old_password: string;
  new_password: string;
  new_password_confirm: string;
}

export default function ProfilePage() {
  const { user, updateUser } = useAuthStore();
  const [isLoading, setIsLoading] = useState(false);
  const [isPasswordLoading, setIsPasswordLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const [passwordError, setPasswordError] = useState('');

  const {
    register: registerProfile,
    handleSubmit: handleSubmitProfile,
    formState: { errors: profileErrors },
    reset: resetProfile,
  } = useForm<ProfileForm>();

  const {
    register: registerPassword,
    handleSubmit: handleSubmitPassword,
    formState: { errors: passwordErrors },
    reset: resetPassword,
  } = useForm<PasswordForm>();

  useEffect(() => {
    if (user) {
      fetchProfile();
    }
  }, [user]);

  const fetchProfile = async () => {
    try {
      const response = await usersAPI.getProfile();
      const profileData = response.data;
      resetProfile({
        first_name: profileData.first_name || '',
        last_name: profileData.last_name || '',
        email: profileData.email || '',
        phone: profileData.phone || '',
      });
      if (user) {
        updateUser({ ...user, ...profileData });
      }
    } catch (error) {
      console.error('Error fetching profile:', error);
    }
  };

  const onSubmitProfile = async (data: ProfileForm) => {
    setIsLoading(true);
    setSuccessMessage('');
    setErrorMessage('');

    try {
      const response = await usersAPI.updateProfile(data);
      updateUser(response.data);
      setSuccessMessage('Profil mis à jour avec succès');
      setTimeout(() => setSuccessMessage(''), 3000);
    } catch (err: any) {
      const errorData = err.response?.data;
      if (errorData?.errors) {
        const errors = Object.values(errorData.errors).flat();
        setErrorMessage((errors as string[]).join(', '));
      } else {
        setErrorMessage(errorData?.detail || 'Une erreur est survenue');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const onSubmitPassword = async (data: PasswordForm) => {
    setIsPasswordLoading(true);
    setPasswordError('');

    try {
      await authAPI.changePassword({
        old_password: data.old_password,
        new_password: data.new_password,
        new_password_confirm: data.new_password_confirm,
      });
      resetPassword();
      setSuccessMessage('Mot de passe modifié avec succès');
      setTimeout(() => setSuccessMessage(''), 3000);
    } catch (err: any) {
      const errorData = err.response?.data;
      if (errorData?.old_password) {
        setPasswordError(errorData.old_password[0] || 'Mot de passe incorrect');
      } else if (errorData?.errors) {
        const errors = Object.values(errorData.errors).flat();
        setPasswordError((errors as string[]).join(', '));
      } else {
        setPasswordError(errorData?.detail || 'Une erreur est survenue');
      }
    } finally {
      setIsPasswordLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-3xl font-bold text-white">Mon Profil</h1>
        <p className="text-white/50 mt-1">Gérez vos informations personnelles et préférences</p>
      </motion.div>

      {/* Success Message */}
      {successMessage && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20"
        >
          <p className="text-sm text-emerald-400">{successMessage}</p>
        </motion.div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Profile Information */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="lg:col-span-2 bento-item"
        >
          <div className="flex items-center gap-3 mb-6">
            <div className="h-12 w-12 rounded-xl flex items-center justify-center" style={{ background: 'var(--gradient-primary)' }}>
              <User className="text-white" size={24} />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-white">Informations personnelles</h2>
              <p className="text-sm text-white/40">Mettez à jour vos informations</p>
            </div>
          </div>

          {errorMessage && (
            <div className="mb-4 p-3 rounded-xl bg-rose-500/10 border border-rose-500/20">
              <p className="text-sm text-rose-400">{errorMessage}</p>
            </div>
          )}

          <form onSubmit={handleSubmitProfile(onSubmitProfile)} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-white/70 mb-2">Prénom</label>
                <input
                  type="text"
                  {...registerProfile('first_name')}
                  className="input-dark"
                  placeholder="Votre prénom"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-white/70 mb-2">Nom</label>
                <input
                  type="text"
                  {...registerProfile('last_name')}
                  className="input-dark"
                  placeholder="Votre nom"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-white/70 mb-2">Email</label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" size={18} />
                <input
                  type="email"
                  {...registerProfile('email', {
                    pattern: {
                      value: /^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$/i,
                      message: 'Email invalide',
                    },
                  })}
                  className="input-dark pl-10"
                  placeholder="votre@email.com"
                />
              </div>
              {profileErrors.email && (
                <p className="mt-1 text-sm text-rose-400">{profileErrors.email.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-white/70 mb-2">Téléphone</label>
              <div className="relative">
                <Phone className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" size={18} />
                <input
                  type="tel"
                  {...registerProfile('phone')}
                  className="input-dark pl-10"
                  placeholder="+33 6 12 34 56 78"
                />
              </div>
            </div>

            <div className="flex items-center gap-3 pt-4">
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                type="submit"
                disabled={isLoading}
                className="btn-primary flex items-center gap-2"
              >
                {isLoading ? (
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                ) : (
                  <Save size={18} />
                )}
                Enregistrer
              </motion.button>
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                type="button"
                onClick={() => resetProfile()}
                disabled={isLoading}
                className="btn-glass flex items-center gap-2"
              >
                <X size={18} />
                Annuler
              </motion.button>
            </div>
          </form>
        </motion.div>

        {/* Account Info & Password */}
        <div className="space-y-6">
          {/* Account Info */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="bento-item"
          >
            <h3 className="text-lg font-semibold text-white mb-4">Informations du compte</h3>
            <div className="space-y-4">
              <div>
                <p className="text-xs text-white/40 uppercase tracking-wider mb-1">Nom d'utilisateur</p>
                <p className="text-white font-medium">{user?.username}</p>
              </div>
              <div>
                <p className="text-xs text-white/40 uppercase tracking-wider mb-1">Type de compte</p>
                <span className="badge badge-purple capitalize">{user?.user_type}</span>
              </div>
              {user?.date_joined && (
                <div>
                  <p className="text-xs text-white/40 uppercase tracking-wider mb-1">Membre depuis</p>
                  <p className="text-white font-medium">
                    {new Date(user.date_joined).toLocaleDateString('fr-FR', {
                      year: 'numeric',
                      month: 'long',
                      day: 'numeric',
                    })}
                  </p>
                </div>
              )}
            </div>
          </motion.div>

          {/* Change Password */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bento-item"
          >
            <div className="flex items-center gap-3 mb-4">
              <div className="h-10 w-10 rounded-xl bg-[var(--bg-tertiary)] flex items-center justify-center">
                <Lock className="text-white/60" size={20} />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-white">Mot de passe</h3>
                <p className="text-xs text-white/40">Mettez à jour votre mot de passe</p>
              </div>
            </div>

            {passwordError && (
              <div className="mb-4 p-3 rounded-xl bg-rose-500/10 border border-rose-500/20">
                <p className="text-sm text-rose-400">{passwordError}</p>
              </div>
            )}

            <form onSubmit={handleSubmitPassword(onSubmitPassword)} className="space-y-3">
              <input
                type="password"
                {...registerPassword('old_password', { required: 'Ce champ est requis' })}
                className="input-dark"
                placeholder="Ancien mot de passe"
              />
              <input
                type="password"
                {...registerPassword('new_password', {
                  required: 'Ce champ est requis',
                  minLength: { value: 8, message: 'Min. 8 caractères' },
                })}
                className="input-dark"
                placeholder="Nouveau mot de passe"
              />
              <input
                type="password"
                {...registerPassword('new_password_confirm', { required: 'Ce champ est requis' })}
                className="input-dark"
                placeholder="Confirmer le mot de passe"
              />

              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                type="submit"
                disabled={isPasswordLoading}
                className="w-full btn-glass flex items-center justify-center gap-2"
              >
                {isPasswordLoading ? (
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                ) : (
                  <Lock size={18} />
                )}
                Changer le mot de passe
              </motion.button>
            </form>
          </motion.div>
        </div>
      </div>

      {/* Settings Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[
          { icon: <Shield size={20} />, title: 'Sécurité', desc: 'Authentification 2FA', color: 'emerald' },
          { icon: <Bell size={20} />, title: 'Notifications', desc: 'Alertes et emails', color: 'blue' },
          { icon: <Palette size={20} />, title: 'Apparence', desc: 'Thème et affichage', color: 'violet' },
        ].map((setting, index) => (
          <motion.button
            key={setting.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 + index * 0.1 }}
            whileHover={{ y: -4, scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="bento-item text-left group"
          >
            <div className={`w-10 h-10 rounded-xl bg-${setting.color}-500/10 flex items-center justify-center mb-3 group-hover:scale-110 transition-transform`}>
              <div className={`text-${setting.color}-400`}>{setting.icon}</div>
            </div>
            <h3 className="font-semibold text-white">{setting.title}</h3>
            <p className="text-sm text-white/40">{setting.desc}</p>
          </motion.button>
        ))}
      </div>
    </div>
  );
}

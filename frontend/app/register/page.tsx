'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { motion } from 'framer-motion';
import { useForm } from 'react-hook-form';
import { Eye, EyeOff, Shield, ArrowRight, Check, User, Mail, Lock, Phone } from 'lucide-react';
import { authAPI } from '@/lib/api';
import { useAuthStore } from '@/store/authStore';

interface RegisterForm {
  username: string;
  email: string;
  password: string;
  password_confirm: string;
  first_name?: string;
  last_name?: string;
  phone?: string;
}

export default function RegisterPage() {
  const router = useRouter();
  const { setAuth } = useAuthStore();
  const [isLoading, setIsLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [step, setStep] = useState(1);

  const {
    register,
    handleSubmit,
    formState: { errors },
    watch,
  } = useForm<RegisterForm>();

  const password = watch('password');

  const onSubmit = async (data: RegisterForm) => {
    setIsLoading(true);
    setError('');

    try {
      const response = await authAPI.register({
        ...data,
        user_type: 'client',
      });
      const { access, refresh, user } = response.data;

      setAuth(user, access, refresh);
      router.push('/dashboard');
    } catch (err: any) {
      const errorData = err.response?.data;
      let errorMessage = "Une erreur est survenue lors de l'inscription";
      
      if (errorData?.errors) {
        const errors = Object.values(errorData.errors).flat();
        errorMessage = (errors as string[]).join(', ');
      } else if (errorData?.detail) {
        errorMessage = errorData.detail;
      } else if (errorData?.message) {
        errorMessage = errorData.message;
      } else if (typeof errorData === 'object') {
        const firstError = Object.values(errorData)[0];
        errorMessage = Array.isArray(firstError) ? firstError[0] : String(firstError);
      }
      
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const features = [
    'Compte sécurisé avec authentification 2FA',
    'Cartes virtuelles et physiques',
    'Virements instantanés',
    'Analytiques financières',
  ];

  return (
    <div className="min-h-screen bg-mesh flex">
      {/* Noise Overlay */}
      <div className="noise-overlay" />
      
      {/* Left Side - Branding */}
      <motion.div 
        initial={{ opacity: 0, x: -50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="hidden lg:flex lg:w-1/2 relative overflow-hidden"
      >
        {/* Gradient Orbs */}
        <div className="absolute top-20 left-20 w-96 h-96 rounded-full opacity-30 blur-3xl" style={{ background: 'var(--accent-primary)' }} />
        <div className="absolute bottom-20 right-20 w-80 h-80 rounded-full opacity-20 blur-3xl" style={{ background: 'var(--accent-secondary)' }} />
        
        <div className="relative z-10 flex flex-col justify-center px-16 text-white">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="flex items-center gap-3 mb-8"
          >
            <div 
              className="flex h-14 w-14 items-center justify-center rounded-2xl"
              style={{ background: 'var(--gradient-primary)', boxShadow: '0 0 40px var(--glow-purple)' }}
            >
              <Shield size={28} />
            </div>
            <span className="text-3xl font-bold">NeoBank</span>
          </motion.div>
          
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="text-5xl font-bold leading-tight mb-6"
          >
            Rejoignez la
            <br />
            <span className="bg-gradient-to-r from-violet-400 to-purple-400 bg-clip-text text-transparent">
              révolution bancaire.
            </span>
          </motion.h1>
          
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="space-y-4 mt-8"
          >
            {features.map((feature, index) => (
              <motion.div
                key={feature}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.5 + index * 0.1 }}
                className="flex items-center gap-3"
              >
                <div className="w-6 h-6 rounded-full bg-emerald-500/20 flex items-center justify-center">
                  <Check size={14} className="text-emerald-400" />
                </div>
                <span className="text-white/70">{feature}</span>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </motion.div>

      {/* Right Side - Form */}
      <motion.div 
        initial={{ opacity: 0, x: 50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="w-full lg:w-1/2 flex items-center justify-center p-8"
      >
        <div className="w-full max-w-md">
          {/* Mobile Logo */}
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="lg:hidden flex items-center justify-center gap-3 mb-8"
          >
            <div 
              className="flex h-12 w-12 items-center justify-center rounded-xl"
              style={{ background: 'var(--gradient-primary)' }}
            >
              <Shield size={24} className="text-white" />
            </div>
            <span className="text-2xl font-bold text-white">NeoBank</span>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <h2 className="text-3xl font-bold text-white mb-2">Créer un compte</h2>
            <p className="text-white/50 mb-8">Commencez votre aventure bancaire</p>
          </motion.div>

          {/* Progress Steps */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.25 }}
            className="flex items-center gap-3 mb-8"
          >
            {[1, 2].map((s) => (
              <div key={s} className="flex items-center gap-3 flex-1">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium transition-all ${
                  step >= s 
                    ? 'bg-violet-500 text-white' 
                    : 'bg-[var(--bg-tertiary)] text-white/40'
                }`}>
                  {step > s ? <Check size={16} /> : s}
                </div>
                {s < 2 && (
                  <div className={`flex-1 h-0.5 rounded transition-all ${
                    step > s ? 'bg-violet-500' : 'bg-[var(--bg-tertiary)]'
                  }`} />
                )}
              </div>
            ))}
          </motion.div>

          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              className="mb-6 p-4 rounded-xl bg-rose-500/10 border border-rose-500/20"
            >
              <p className="text-rose-400 text-sm">{error}</p>
            </motion.div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
            {step === 1 && (
              <>
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.3 }}
                >
                  <label className="block text-sm font-medium text-white/70 mb-2">
                    Nom d'utilisateur
                  </label>
                  <div className="relative">
                    <User size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
                    <input
                      type="text"
                      {...register('username', { required: 'Ce champ est requis' })}
                      className="input-dark pl-10"
                      placeholder="Choisissez un nom d'utilisateur"
                    />
                  </div>
                  {errors.username && (
                    <p className="mt-2 text-sm text-rose-400">{errors.username.message}</p>
                  )}
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 }}
                >
                  <label className="block text-sm font-medium text-white/70 mb-2">
                    Email
                  </label>
                  <div className="relative">
                    <Mail size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
                    <input
                      type="email"
                      {...register('email', { 
                        required: 'Ce champ est requis',
                        pattern: {
                          value: /^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$/i,
                          message: 'Adresse email invalide',
                        },
                      })}
                      className="input-dark pl-10"
                      placeholder="Entrez votre email"
                    />
                  </div>
                  {errors.email && (
                    <p className="mt-2 text-sm text-rose-400">{errors.email.message}</p>
                  )}
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.5 }}
                >
                  <label className="block text-sm font-medium text-white/70 mb-2">
                    Téléphone (optionnel)
                  </label>
                  <div className="relative">
                    <Phone size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
                    <input
                      type="tel"
                      {...register('phone')}
                      className="input-dark pl-10"
                      placeholder="+33 6 12 34 56 78"
                    />
                  </div>
                </motion.div>

                <motion.button
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.6 }}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  type="button"
                  onClick={() => setStep(2)}
                  className="w-full btn-primary flex items-center justify-center gap-2 py-4 text-base"
                >
                  Continuer
                  <ArrowRight size={18} />
                </motion.button>
              </>
            )}

            {step === 2 && (
              <>
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.3 }}
                >
                  <label className="block text-sm font-medium text-white/70 mb-2">
                    Mot de passe
                  </label>
                  <div className="relative">
                    <Lock size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
                    <input
                      type={showPassword ? 'text' : 'password'}
                      {...register('password', { 
                        required: 'Ce champ est requis',
                        minLength: {
                          value: 8,
                          message: 'Le mot de passe doit contenir au moins 8 caractères',
                        },
                      })}
                      className="input-dark pl-10 pr-12"
                      placeholder="Créez un mot de passe fort"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-3 top-1/2 -translate-y-1/2 p-1 text-white/40 hover:text-white/60 transition-colors"
                    >
                      {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                    </button>
                  </div>
                  {errors.password && (
                    <p className="mt-2 text-sm text-rose-400">{errors.password.message}</p>
                  )}
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 }}
                >
                  <label className="block text-sm font-medium text-white/70 mb-2">
                    Confirmer le mot de passe
                  </label>
                  <div className="relative">
                    <Lock size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
                    <input
                      type={showPassword ? 'text' : 'password'}
                      {...register('password_confirm', { 
                        required: 'Ce champ est requis',
                        validate: (value) => value === password || 'Les mots de passe ne correspondent pas',
                      })}
                      className="input-dark pl-10"
                      placeholder="Confirmez votre mot de passe"
                    />
                  </div>
                  {errors.password_confirm && (
                    <p className="mt-2 text-sm text-rose-400">{errors.password_confirm.message}</p>
                  )}
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.5 }}
                  className="flex items-start gap-3"
                >
                  <input 
                    type="checkbox" 
                    required
                    className="mt-1 w-4 h-4 rounded border-white/20 bg-[var(--bg-tertiary)] text-violet-500 focus:ring-violet-500 focus:ring-offset-0"
                  />
                  <span className="text-sm text-white/50">
                    J'accepte les{' '}
                    <Link href="/terms" className="text-violet-400 hover:text-violet-300">
                      conditions d'utilisation
                    </Link>{' '}
                    et la{' '}
                    <Link href="/privacy" className="text-violet-400 hover:text-violet-300">
                      politique de confidentialité
                    </Link>
                  </span>
                </motion.div>

                <div className="flex gap-3">
                  <motion.button
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.6 }}
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    type="button"
                    onClick={() => setStep(1)}
                    className="flex-1 btn-glass py-4 text-base"
                  >
                    Retour
                  </motion.button>

                  <motion.button
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.6 }}
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    type="submit"
                    disabled={isLoading}
                    className="flex-1 btn-primary flex items-center justify-center gap-2 py-4 text-base disabled:opacity-50"
                  >
                    {isLoading ? (
                      <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    ) : (
                      <>
                        Créer mon compte
                        <ArrowRight size={18} />
                      </>
                    )}
                  </motion.button>
                </div>
              </>
            )}
          </form>

          <motion.p
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.7 }}
            className="mt-8 text-center text-white/50"
          >
            Déjà un compte ?{' '}
            <Link href="/login" className="text-violet-400 hover:text-violet-300 font-medium transition-colors">
              Se connecter
            </Link>
          </motion.p>
        </div>
      </motion.div>
    </div>
  );
}

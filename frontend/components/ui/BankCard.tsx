'use client';

import { useState, useRef } from 'react';
import { motion, useMotionValue, useTransform, useSpring } from 'framer-motion';
import { Eye, EyeOff, Wifi, CreditCard } from 'lucide-react';

interface BankCardProps {
  cardNumber: string;
  holderName: string;
  expiryDate: string;
  cvv?: string;
  balance?: number;
  cardType?: 'visa' | 'mastercard';
  status?: 'active' | 'blocked';
  variant?: 'default' | 'premium' | 'platinum';
}

export default function BankCard({
  cardNumber = '**** **** **** 1234',
  holderName = 'John Doe',
  expiryDate = '12/28',
  cvv = '***',
  balance,
  cardType = 'visa',
  status = 'active',
  variant = 'default',
}: BankCardProps) {
  const [isFlipped, setIsFlipped] = useState(false);
  const [showCVV, setShowCVV] = useState(false);
  const cardRef = useRef<HTMLDivElement>(null);

  const x = useMotionValue(0);
  const y = useMotionValue(0);

  const mouseXSpring = useSpring(x, { stiffness: 500, damping: 50 });
  const mouseYSpring = useSpring(y, { stiffness: 500, damping: 50 });

  const rotateX = useTransform(mouseYSpring, [-0.5, 0.5], ['8deg', '-8deg']);
  const rotateY = useTransform(mouseXSpring, [-0.5, 0.5], ['-8deg', '8deg']);

  const gradients = {
    default: 'linear-gradient(135deg, #1e1e2e 0%, #2d2d44 50%, #1a1a2e 100%)',
    premium: 'linear-gradient(135deg, #1a1a2e 0%, #4c1d95 50%, #7c3aed 100%)',
    platinum: 'linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%)',
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!cardRef.current) return;
    const rect = cardRef.current.getBoundingClientRect();
    const width = rect.width;
    const height = rect.height;
    const mouseX = e.clientX - rect.left;
    const mouseY = e.clientY - rect.top;
    const xPct = mouseX / width - 0.5;
    const yPct = mouseY / height - 0.5;
    x.set(xPct);
    y.set(yPct);
  };

  const handleMouseLeave = () => {
    x.set(0);
    y.set(0);
  };

  const formatCardNumber = (num: string) => {
    return num.replace(/(.{4})/g, '$1 ').trim();
  };

  return (
    <div className="perspective-1000 w-full max-w-[420px]">
      <motion.div
        ref={cardRef}
        className={`relative w-full aspect-[1.586/1] cursor-pointer ${isFlipped ? 'card-3d flipped' : 'card-3d'}`}
        style={{
          rotateX: isFlipped ? 0 : rotateX,
          rotateY: isFlipped ? 180 : rotateY,
          transformStyle: 'preserve-3d',
        }}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
        onClick={() => setIsFlipped(!isFlipped)}
        whileHover={{ scale: 1.02 }}
        transition={{ duration: 0.2 }}
      >
        {/* Front of Card */}
        <motion.div
          className="absolute inset-0 rounded-3xl p-6 flex flex-col justify-between overflow-hidden"
          style={{
            background: gradients[variant],
            backfaceVisibility: 'hidden',
            boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5), 0 0 60px rgba(139, 92, 246, 0.15)',
          }}
        >
          {/* Shine Effect */}
          <div 
            className="absolute inset-0 opacity-30 pointer-events-none"
            style={{
              background: 'linear-gradient(105deg, transparent 40%, rgba(255, 255, 255, 0.1) 45%, rgba(255, 255, 255, 0.2) 50%, rgba(255, 255, 255, 0.1) 55%, transparent 60%)',
            }}
          />
          
          {/* Holographic Effect */}
          <motion.div
            className="absolute inset-0 opacity-20 pointer-events-none"
            style={{
              background: 'linear-gradient(45deg, #ff0080, #7928ca, #0070f3, #00dfd8, #ff0080)',
              backgroundSize: '400% 400%',
            }}
            animate={{
              backgroundPosition: ['0% 50%', '100% 50%', '0% 50%'],
            }}
            transition={{
              duration: 5,
              repeat: Infinity,
              ease: 'linear',
            }}
          />

          {/* Top Row */}
          <div className="relative z-10 flex justify-between items-start">
            <div>
              <Wifi className="text-white/70 rotate-90" size={28} />
            </div>
            <div className="flex items-center gap-2">
              {status === 'blocked' && (
                <span className="px-2 py-1 rounded-full bg-red-500/20 text-red-400 text-xs font-medium">
                  Bloquée
                </span>
              )}
              {cardType === 'visa' ? (
                <svg className="h-8 w-auto" viewBox="0 0 50 16" fill="white">
                  <path d="M19.5 1.5L17 14.5H14L16.5 1.5H19.5ZM34 1.5C33.3 1.5 32.7 1.8 32.4 2.4L27 14.5H30.5L31.1 12.7H35.3L35.7 14.5H39L36.1 1.5H34ZM31.8 10.2L33.5 5L34.5 10.2H31.8ZM26 1.5L23.5 10.5L23 8C22.5 6.2 21 4.5 19.3 3.5L22.3 14.5H25.8L30 1.5H26ZM12 1.5L8 14.5H11.5L15.5 1.5H12Z"/>
                </svg>
              ) : (
                <div className="flex -space-x-2">
                  <div className="w-6 h-6 rounded-full bg-red-500 opacity-80" />
                  <div className="w-6 h-6 rounded-full bg-yellow-500 opacity-80" />
                </div>
              )}
            </div>
          </div>

          {/* Balance (Optional) */}
          {balance !== undefined && (
            <div className="relative z-10 my-2">
              <p className="text-white/50 text-xs font-medium tracking-wider uppercase">Solde disponible</p>
              <p className="text-white text-2xl font-bold tracking-tight">
                {balance.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' })}
              </p>
            </div>
          )}

          {/* Card Number */}
          <div className="relative z-10">
            <p className="text-white text-xl md:text-2xl font-mono tracking-[0.2em] font-medium">
              {formatCardNumber(cardNumber)}
            </p>
          </div>

          {/* Bottom Row */}
          <div className="relative z-10 flex justify-between items-end">
            <div>
              <p className="text-white/50 text-[10px] uppercase tracking-widest mb-1">Titulaire</p>
              <p className="text-white font-medium tracking-wide uppercase">{holderName}</p>
            </div>
            <div className="text-right">
              <p className="text-white/50 text-[10px] uppercase tracking-widest mb-1">Expire</p>
              <p className="text-white font-medium tracking-wide">{expiryDate}</p>
            </div>
          </div>

          {/* Chip */}
          <div 
            className="absolute left-6 top-1/2 -translate-y-1/2 w-12 h-9 rounded-lg"
            style={{
              background: 'linear-gradient(135deg, #d4af37 0%, #f5d77a 50%, #c5a028 100%)',
              boxShadow: 'inset 0 1px 2px rgba(255,255,255,0.4), inset 0 -1px 2px rgba(0,0,0,0.2)',
            }}
          >
            <div className="absolute inset-1 grid grid-cols-2 gap-0.5">
              {[...Array(6)].map((_, i) => (
                <div key={i} className="bg-yellow-700/40 rounded-sm" />
              ))}
            </div>
          </div>
        </motion.div>

        {/* Back of Card */}
        <motion.div
          className="absolute inset-0 rounded-3xl overflow-hidden"
          style={{
            background: gradients[variant],
            backfaceVisibility: 'hidden',
            transform: 'rotateY(180deg)',
            boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5)',
          }}
        >
          {/* Magnetic Strip */}
          <div className="w-full h-14 bg-black/80 mt-6" />
          
          {/* Signature & CVV */}
          <div className="px-6 mt-6">
            <div className="flex gap-4">
              <div className="flex-1 h-10 rounded bg-white/10 relative">
                <div className="absolute inset-0 flex items-center justify-end px-4">
                  <span className="text-white font-mono italic text-sm opacity-60">
                    {holderName}
                  </span>
                </div>
              </div>
              <div className="w-16">
                <p className="text-white/50 text-[10px] uppercase tracking-widest mb-1">CVV</p>
                <div 
                  className="h-8 rounded bg-white flex items-center justify-center cursor-pointer"
                  onClick={(e) => {
                    e.stopPropagation();
                    setShowCVV(!showCVV);
                  }}
                >
                  <span className="text-black font-mono font-bold">
                    {showCVV ? cvv : '***'}
                  </span>
                </div>
              </div>
            </div>
            
            <p className="text-white/30 text-xs mt-6 leading-relaxed">
              Cette carte est la propriété de la banque. En cas de perte ou de vol, 
              veuillez contacter immédiatement le service client.
            </p>
          </div>

          {/* Card Type Logo */}
          <div className="absolute bottom-6 right-6">
            {cardType === 'visa' ? (
              <svg className="h-6 w-auto" viewBox="0 0 50 16" fill="white" opacity={0.5}>
                <path d="M19.5 1.5L17 14.5H14L16.5 1.5H19.5ZM34 1.5C33.3 1.5 32.7 1.8 32.4 2.4L27 14.5H30.5L31.1 12.7H35.3L35.7 14.5H39L36.1 1.5H34ZM31.8 10.2L33.5 5L34.5 10.2H31.8ZM26 1.5L23.5 10.5L23 8C22.5 6.2 21 4.5 19.3 3.5L22.3 14.5H25.8L30 1.5H26ZM12 1.5L8 14.5H11.5L15.5 1.5H12Z"/>
              </svg>
            ) : (
              <div className="flex -space-x-2 opacity-50">
                <div className="w-5 h-5 rounded-full bg-red-500" />
                <div className="w-5 h-5 rounded-full bg-yellow-500" />
              </div>
            )}
          </div>
        </motion.div>
      </motion.div>

      {/* Flip Hint */}
      <motion.p 
        className="text-center text-sm text-white/30 mt-4"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1 }}
      >
        Cliquez pour {isFlipped ? 'voir le recto' : 'voir le verso'}
      </motion.p>
    </div>
  );
}


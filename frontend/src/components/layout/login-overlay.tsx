import { useState } from 'react';
import { motion } from 'framer-motion';
import { Sparkles, Lock, Mail, User } from 'lucide-react';
import { useAuth } from '../../context/auth-context';
import { Input } from '../ui/input';
import { PrimaryButton, SecondaryButton } from '../ui/button';
import { Card } from '../ui/card';
import { Badge } from '../ui/badge';

export function LoginOverlay() {
  const { login, register } = useAuth();
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);

    try {
      if (isLogin) {
        await login(email, password);
      } else {
        if (password.length < 6) {
          setError('Password must be at least 6 characters.');
          setSubmitting(false);
          return;
        }
        await register(email, fullName, password);
      }
    } catch (err: any) {
      console.error(err);
      if (err.response?.data?.detail) {
        setError(err.response.data.detail);
      } else {
        setError('Authentication failed. Please check your credentials.');
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 px-4 backdrop-blur-md">
      <motion.div
        animate={{ opacity: 1, y: 0, scale: 1 }}
        className="w-full max-w-md"
        initial={{ opacity: 0, y: 20, scale: 0.98 }}
        transition={{ duration: 0.4 }}
      >
        <Card className="p-8 border border-white/10 bg-slate-900/60 shadow-[0_30px_90px_rgba(2,6,23,0.6)]">
          <div className="text-center">
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-[rgb(var(--primary))] to-[rgb(var(--accent))] text-white shadow-lg shadow-blue-500/20">
              <Sparkles className="h-6 w-6" />
            </div>
            <h2 className="mt-6 text-2xl font-bold tracking-tight text-white">
              {isLogin ? 'Access Command Center' : 'Register Operator Account'}
            </h2>
            <p className="mt-2 text-sm text-[rgb(var(--muted))]">
              {isLogin
                ? 'Sign in to access real-time parking intelligence'
                : 'Create an analyst account to configure telemetry preferences'}
            </p>
          </div>

          <form className="mt-8 space-y-4" onSubmit={handleSubmit}>
            {error && (
              <motion.div
                animate={{ opacity: 1, y: 0 }}
                className="rounded-2xl border border-red-500/20 bg-red-500/8 px-4 py-3 text-sm text-red-400"
                initial={{ opacity: 0, y: -5 }}
              >
                {error}
              </motion.div>
            )}

            {!isLogin && (
              <div className="space-y-1.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]" htmlFor="fullName">
                  Full Name
                </label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-[rgb(var(--muted))]">
                    <User className="h-4 w-4" />
                  </span>
                  <Input
                    required
                    className="pl-11"
                    id="fullName"
                    name="fullName"
                    placeholder="Operator Name"
                    type="text"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                  />
                </div>
              </div>
            )}

            <div className="space-y-1.5">
              <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]" htmlFor="email">
                Email Address
              </label>
              <div className="relative">
                <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-[rgb(var(--muted))]">
                  <Mail className="h-4 w-4" />
                </span>
                <Input
                  required
                  className="pl-11"
                  id="email"
                  name="email"
                  placeholder="name@parksense.ai"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold uppercase tracking-wider text-[rgb(var(--muted))]" htmlFor="password">
                Password
              </label>
              <div className="relative">
                <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-[rgb(var(--muted))]">
                  <Lock className="h-4 w-4" />
                </span>
                <Input
                  required
                  className="pl-11"
                  id="password"
                  name="password"
                  placeholder="••••••••"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
            </div>

            <div className="pt-2">
              <PrimaryButton className="w-full justify-center" disabled={submitting} type="submit">
                {submitting ? 'Authenticating...' : isLogin ? 'Sign In' : 'Register Operator'}
              </PrimaryButton>
            </div>
          </form>

          <div className="mt-6 flex flex-col gap-4 border-t border-white/5 pt-6 text-center text-sm">
            <p className="text-[rgb(var(--muted))]">
              {isLogin ? "Don't have an operator account?" : 'Already have an account?'}
            </p>
            <SecondaryButton
              onClick={() => {
                setIsLogin(!isLogin);
                setError(null);
              }}
              type="button"
            >
              {isLogin ? 'Create Account' : 'Sign In Instead'}
            </SecondaryButton>
          </div>
        </Card>
      </motion.div>
    </div>
  );
}

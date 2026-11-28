import { useState } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../../context/auth-context';

export function LoginOverlay() {
  const { login, register } = useAuth();
  const [isRegister, setIsRegister] = useState(false);
  const [email, setEmail] = useState('alex.morgan@example.com');
  const [password, setPassword] = useState('password123');
  const [fullName, setFullName] = useState('Alex Morgan');
  const [rememberMe, setRememberMe] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      if (isRegister) {
        await register(email, fullName, password);
      } else {
        await login(email, password);
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleQuickLogin = (role: 'user' | 'admin') => {
    if (role === 'admin') {
      login('admin@mits.ac.in', 'admin123');
    } else {
      login('alex.morgan@example.com', 'password123');
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-md">
      <motion.div
        animate={{ opacity: 1, scale: 1 }}
        className="flex w-full max-w-4xl overflow-hidden rounded-3xl bg-white shadow-2xl"
        initial={{ opacity: 0, scale: 0.95 }}
        transition={{ duration: 0.3 }}
      >
        {/* Left Navy Column matching Figure 4.2 */}
        <div className="hidden w-5/12 flex-col justify-between bg-[#0f233a] p-10 text-white md:flex">
          <div>
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#00a896] text-2xl font-black text-white shadow-md">
              P
            </div>
            <h1 className="mt-8 text-3xl font-bold tracking-tight text-white">ParkWise</h1>
            <p className="mt-2 text-xl font-semibold text-white/90">Find your space.</p>
            <p className="mt-4 text-sm leading-relaxed text-slate-300">
              Intelligent parking recommendations and clear indoor navigation, all in one place.
            </p>
          </div>

          <div className="mt-12 flex gap-3">
            <span className="flex h-12 w-12 items-center justify-center rounded-xl border border-white/20 bg-white/10 text-sm font-semibold">
              P1
            </span>
            <span className="flex h-12 w-12 items-center justify-center rounded-xl border border-white/20 bg-white/10 text-sm font-semibold">
              P2
            </span>
            <span className="flex h-12 w-12 items-center justify-center rounded-xl border border-white/20 bg-white/10 text-sm font-semibold">
              P3
            </span>
          </div>
        </div>

        {/* Right Form Column matching Figure 4.2 */}
        <div className="flex w-full flex-col justify-center p-8 text-slate-800 md:w-7/12 md:p-12">
          <div className="mb-6">
            <h2 className="text-2xl font-bold text-slate-900">
              {isRegister ? 'Create an account' : 'Welcome back'}
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              {isRegister
                ? 'Register your profile to access smart parking allocation.'
                : 'Sign in to continue to your parking dashboard.'}
            </p>
          </div>

          <form className="space-y-4" onSubmit={handleSubmit}>
            {isRegister && (
              <div>
                <label className="block text-xs font-semibold text-slate-700">Full name</label>
                <input
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm text-slate-900 focus:border-blue-500 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Alex Morgan"
                  required
                  type="text"
                  value={fullName}
                />
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-slate-700">Email address</label>
              <input
                className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm text-slate-900 focus:border-blue-500 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                onChange={(e) => setEmail(e.target.value)}
                placeholder="alex.morgan@example.com"
                required
                type="email"
                value={email}
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700">Password</label>
              <input
                className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm text-slate-900 focus:border-blue-500 focus:bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••••••"
                required
                type="password"
                value={password}
              />
            </div>

            <div className="flex items-center justify-between text-xs">
              <label className="flex items-center gap-2 cursor-pointer text-slate-600">
                <input
                  checked={rememberMe}
                  className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  onChange={(e) => setRememberMe(e.target.checked)}
                  type="checkbox"
                />
                Remember me
              </label>
              <a className="text-blue-600 hover:underline" href="#forgot" onClick={(e) => e.preventDefault()}>
                Forgot password?
              </a>
            </div>

            <button
              className="mt-2 w-full rounded-xl bg-blue-600 py-3 text-sm font-semibold text-white shadow-md shadow-blue-500/20 transition hover:bg-blue-700 disabled:opacity-50"
              disabled={submitting}
              type="submit"
            >
              {submitting ? 'Authenticating...' : isRegister ? 'Create account' : 'Sign in'}
            </button>
          </form>

          {/* Quick Demo Login Bar for easy teacher demonstration */}
          <div className="mt-6 border-t border-slate-100 pt-4">
            <p className="text-xs font-medium text-slate-400 text-center mb-2">1-Click Demo Login:</p>
            <div className="flex gap-2">
              <button
                className="flex-1 rounded-lg border border-slate-200 bg-slate-50 py-1.5 text-xs font-medium text-slate-700 hover:bg-blue-50 hover:border-blue-200"
                onClick={() => handleQuickLogin('user')}
                type="button"
              >
                Sign in as Alex Morgan (User)
              </button>
              <button
                className="flex-1 rounded-lg border border-slate-200 bg-slate-50 py-1.5 text-xs font-medium text-slate-700 hover:bg-blue-50 hover:border-blue-200"
                onClick={() => handleQuickLogin('admin')}
                type="button"
              >
                Sign in as Administrator
              </button>
            </div>
          </div>

          <div className="mt-4 text-center text-xs text-slate-500">
            {isRegister ? (
              <p>
                Already have an account?{' '}
                <button
                  className="font-semibold text-blue-600 hover:underline"
                  onClick={() => setIsRegister(false)}
                  type="button"
                >
                  Sign in
                </button>
              </p>
            ) : (
              <p>
                New to ParkWise?{' '}
                <button
                  className="font-semibold text-blue-600 hover:underline"
                  onClick={() => setIsRegister(true)}
                  type="button"
                >
                  Create an account
                </button>
              </p>
            )}
          </div>
        </div>
      </motion.div>
    </div>
  );
}

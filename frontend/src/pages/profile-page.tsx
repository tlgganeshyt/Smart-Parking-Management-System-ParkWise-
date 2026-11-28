import { AppLayout } from '../components/layout/app-layout';
import { useAuth } from '../context/auth-context';

export function ProfilePage() {
  const { user } = useAuth();

  return (
    <AppLayout>
      <div className="space-y-8">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Capstone Project & Profile</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Academic report verification and authenticated user credentials
          </p>
        </div>

        {/* User Account Card */}
        <div className="rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
          <h2 className="text-lg font-bold text-slate-900 mb-4">Active User Profile</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 text-sm">
            <div>
              <p className="text-xs font-semibold text-slate-500">Full Name</p>
              <p className="text-base font-bold text-slate-900 mt-1">{user?.full_name || 'Alex Morgan'}</p>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-500">Email Address</p>
              <p className="text-base font-bold text-slate-900 mt-1">{user?.email || 'alex.morgan@example.com'}</p>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-500">System Role</p>
              <span className="inline-block mt-1 rounded-full bg-blue-100 text-blue-800 px-3 py-0.5 text-xs font-bold uppercase">
                {user?.role || 'user'}
              </span>
            </div>
          </div>
        </div>

        {/* Capstone Project Bonafide Report Card */}
        <div className="rounded-2xl bg-white p-8 shadow-sm border border-slate-100 space-y-6">
          <div className="border-b border-slate-100 pb-4 text-center">
            <span className="text-xs font-bold uppercase tracking-widest text-blue-600">
              Department of Computer Science & Engineering
            </span>
            <h2 className="text-xl font-black text-slate-900 mt-1">
              MADANAPALLE INSTITUTE OF TECHNOLOGY & SCIENCE
            </h2>
            <p className="text-xs text-slate-500">
              (UGC – Autonomous, Affiliated to JNTUA, Ananthapuramu) • Angallu, Madanapalle – 517335
            </p>
          </div>

          <div className="rounded-xl border border-blue-100 bg-blue-50/50 p-6 text-center">
            <p className="text-xs font-bold text-blue-900 uppercase tracking-wider">CAPSTONE PROJECT REPORT</p>
            <h3 className="text-lg font-black text-slate-900 mt-1">
              Smart Parking Management System
            </h3>
            <p className="text-xs text-slate-600 mt-1">
              An AI-Based Intelligent Parking Allocation and Dynamic Path Optimization System
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-2">
            {/* Team Members */}
            <div className="rounded-xl border border-slate-100 bg-slate-50/80 p-5">
              <h4 className="text-xs font-bold uppercase text-slate-500 tracking-wider mb-3">
                Submitted By (Team Members)
              </h4>
              <ul className="space-y-2 text-sm text-slate-800 font-semibold">
                <li className="flex justify-between border-b border-slate-200/50 pb-1.5">
                  <span>G. ESWAR</span>
                  <span className="font-mono text-slate-500">24691A05B3</span>
                </li>
                <li className="flex justify-between border-b border-slate-200/50 pb-1.5">
                  <span>P. GANESH</span>
                  <span className="font-mono text-slate-500">24691A05C4</span>
                </li>
                <li className="flex justify-between border-b border-slate-200/50 pb-1.5">
                  <span>T. GANESH</span>
                  <span className="font-mono text-slate-500">24691A05C5</span>
                </li>
                <li className="flex justify-between">
                  <span>V. GANESH</span>
                  <span className="font-mono text-slate-500">24691A05C6</span>
                </li>
              </ul>
            </div>

            {/* Academic Supervision */}
            <div className="rounded-xl border border-slate-100 bg-slate-50/80 p-5 space-y-4">
              <div>
                <p className="text-xs font-bold uppercase text-slate-500 tracking-wider">Project Guide</p>
                <p className="text-sm font-bold text-slate-900 mt-1">Mrs. M. Sri Lakshmi Preethi</p>
                <p className="text-xs text-slate-500">Assistant Professor, Department of CSE</p>
              </div>

              <div>
                <p className="text-xs font-bold uppercase text-slate-500 tracking-wider">Head of the Department</p>
                <p className="text-sm font-bold text-slate-900 mt-1">Dr. M. Sreedevi</p>
                <p className="text-xs text-slate-500">Professor & Head, Department of CSE</p>
              </div>

              <div className="text-[11px] text-slate-400 border-t border-slate-200/50 pt-2">
                Academic Year: 2025-2026 / 2026-2027 • B.Tech in Computer Science & Engineering
              </div>
            </div>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}

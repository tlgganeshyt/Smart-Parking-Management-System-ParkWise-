import { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Compass, Calendar, Clock, CheckCircle2, AlertTriangle, 
  Search, ArrowUpDown, ChevronLeft, ChevronRight, FileSpreadsheet, FileText, IndianRupee 
} from 'lucide-react';

import { AppLayout } from '../components/layout/app-layout';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { SecondaryButton } from '../components/ui/button';
import api from '../services/api';

interface AllocationHistoryItem {
  id: string;
  slot_id: string;
  slot_code: string;
  user_id: string | null;
  owner_name: string;
  license_plate: string;
  lot_name: string;
  state: string;
  city: string;
  zone_name: string;
  allocated_at: string;
  released_at: string | null;
  duration_minutes: number;
  parking_fee: number;
  payment_method: string;
  status: string;
  is_active: boolean;
}

export function ParkingHistoryPage() {
  const [history, setHistory] = useState<AllocationHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  // Filter/Sort/Pagination States
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [cityFilter, setCityFilter] = useState('ALL');
  const [sortField, setSortField] = useState<'allocated_at' | 'parking_fee'>('allocated_at');
  const [sortDirection, setSortDirection] = useState<'asc' | 'desc'>('desc');
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 12;

  const fetchHistory = async () => {
    try {
      setLoading(true);
      const res = await api.get<AllocationHistoryItem[]>('/parking/allocations/history');
      setHistory(res.data);
    } catch (err) {
      console.error('Error fetching parking history sessions:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  // Compute unique cities in history for filter dropdown
  const uniqueCities = useMemo(() => {
    const cities = new Set<string>();
    history.forEach(item => {
      if (item.city) cities.add(item.city);
    });
    return Array.from(cities).sort();
  }, [history]);

  // Filter & Sort Logic
  const filteredAndSorted = useMemo(() => {
    let result = [...history];

    // Search query match
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      result = result.filter(item => 
        item.id.toLowerCase().includes(q) ||
        item.owner_name.toLowerCase().includes(q) ||
        item.license_plate.toLowerCase().includes(q) ||
        item.lot_name.toLowerCase().includes(q) ||
        item.slot_code.toLowerCase().includes(q)
      );
    }

    // Status Filter match
    if (statusFilter !== 'ALL') {
      result = result.filter(item => item.status === statusFilter);
    }

    // City Filter match
    if (cityFilter !== 'ALL') {
      result = result.filter(item => item.city === cityFilter);
    }

    // Sort matching field
    result.sort((a, b) => {
      let aVal: any = a[sortField];
      let bVal: any = b[sortField];

      if (sortField === 'allocated_at') {
        aVal = new Date(a.allocated_at).getTime();
        bVal = new Date(b.allocated_at).getTime();
      }

      if (aVal < bVal) return sortDirection === 'asc' ? -1 : 1;
      if (aVal > bVal) return sortDirection === 'asc' ? 1 : -1;
      return 0;
    });

    return result;
  }, [history, searchQuery, statusFilter, cityFilter, sortField, sortDirection]);

  // Pagination matching
  const totalPages = Math.ceil(filteredAndSorted.length / itemsPerPage) || 1;
  const paginatedItems = useMemo(() => {
    const start = (currentPage - 1) * itemsPerPage;
    return filteredAndSorted.slice(start, start + itemsPerPage);
  }, [filteredAndSorted, currentPage]);

  // Reset page on filter update
  useEffect(() => {
    setCurrentPage(1);
  }, [searchQuery, statusFilter, cityFilter]);

  const handleSort = (field: 'allocated_at' | 'parking_fee') => {
    if (sortField === field) {
      setSortDirection(prev => prev === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('desc');
    }
  };

  // CSV Export utility
  const handleExportCSV = () => {
    const headers = ['Session ID', 'Owner', 'Vehicle Plate', 'Facility', 'City', 'State', 'Bay Code', 'Allocated At', 'Released At', 'Duration (min)', 'Fee (INR)', 'Status'];
    const rows = filteredAndSorted.map(a => [
      a.id,
      `"${a.owner_name}"`,
      a.license_plate,
      `"${a.lot_name}"`,
      a.city,
      a.state,
      a.slot_code,
      a.allocated_at,
      a.released_at || '---',
      a.duration_minutes,
      a.parking_fee.toFixed(2),
      a.status
    ]);
    const csvContent = [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', `parksense_history_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // PDF Export Printable Page layout
  const handleExportPDF = () => {
    const printWindow = window.open('', '_blank');
    if (!printWindow) return;
    
    const tableRows = filteredAndSorted.map(a => `
      <tr>
        <td style="padding: 10px; border-bottom: 1px solid #ddd; font-family: monospace;">${a.id}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${a.owner_name}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${a.license_plate}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${a.lot_name} (${a.city})</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd; font-weight: bold;">${a.slot_code}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${new Date(a.allocated_at).toLocaleString()}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd;">${a.released_at ? new Date(a.released_at).toLocaleString() : '---'}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd; font-weight: bold; color: ${a.status === 'active' ? '#10b981' : a.status === 'cancelled' ? '#ef4444' : '#6b7280'}">${a.status.toUpperCase()}</td>
        <td style="padding: 10px; border-bottom: 1px solid #ddd; font-weight: bold;">₹${a.parking_fee.toFixed(0)}</td>
      </tr>
    `).join('');

    printWindow.document.write(`
      <html>
        <head>
          <title>ParkSense AI -- Parking Sessions Report</title>
          <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 30px; color: #1e293b; }
            h2 { color: #4f46e5; border-bottom: 2px solid #e2e8f0; padding-bottom: 10px; margin-bottom: 4px; }
            .header-info { font-size: 11px; color: #64748b; margin-bottom: 20px; }
            table { width: 100%; border-collapse: collapse; margin-top: 15px; font-size: 11px; }
            th { background-color: #f8fafc; text-align: left; padding: 12px 10px; border-bottom: 2px solid #cbd5e1; color: #475569; font-weight: bold; }
          </tr>
          </style>
        </head>
        <body>
          <h2>ParkSense AI Smart Parking Audit Report</h2>
          <div class="header-info">
            Generated: ${new Date().toLocaleString()} &bull; Total Sessions: ${filteredAndSorted.length}
          </div>
          <table>
            <thead>
              <tr>
                <th>Session ID</th>
                <th>Owner</th>
                <th>Vehicle Plate</th>
                <th>Facility</th>
                <th>Bay Code</th>
                <th>Allocated At</th>
                <th>Released At</th>
                <th>Status</th>
                <th>Fee</th>
              </tr>
            </thead>
            <tbody>
              ${tableRows}
            </tbody>
          </table>
          <script>
            window.onload = function() {
              window.print();
              window.close();
            };
          </script>
        </body>
      </html>
    `);
    printWindow.document.close();
  };

  if (loading) {
    return (
      <AppLayout>
        <div className="flex min-h-[400px] items-center justify-center">
          <div className="flex flex-col items-center gap-3">
            <Compass className="h-8 w-8 animate-spin text-[rgb(var(--secondary))]" />
            <p className="text-sm text-[rgb(var(--muted))]">Accessing parking history log broker...</p>
          </div>
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between border-b border-white/5 pb-4">
          <div>
            <h2 className="text-3xl font-semibold tracking-tight text-white sm:text-4xl">Parking History & Logs</h2>
            <p className="mt-3 max-w-3xl text-sm leading-6 text-[rgb(var(--muted))]">
              Audit the system history databases, filter allocations by status and city, and generate compliance reports.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Badge variant="info" className="bg-indigo-500/10 border-indigo-500/20 text-indigo-400">Database Sync Stable</Badge>
            <Badge variant="success" className="bg-emerald-500/10 border-emerald-500/20 text-emerald-400">{history.length} Total Sessions</Badge>
          </div>
        </div>

        {/* Filters and Search Bar */}
        <Card className="p-4 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div className="flex flex-1 flex-col md:flex-row gap-3">
            {/* Search query */}
            <div className="relative flex-1 max-w-md">
              <Search className="pointer-events-none absolute left-3.5 top-3.5 h-4 w-4 text-[rgb(var(--muted))]" />
              <input
                type="text"
                placeholder="Search owner, plate, facility, session ID..."
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                className="block w-full rounded-xl border border-white/8 bg-slate-900 pl-10 pr-4 py-2.5 text-xs text-white placeholder-slate-400 focus:border-[rgb(var(--secondary))] focus:ring-1 focus:ring-[rgb(var(--secondary)/0.18)] outline-none"
              />
            </div>

            {/* Status Filter */}
            <select
              value={statusFilter}
              onChange={e => setStatusFilter(e.target.value)}
              className="block rounded-xl border border-white/8 bg-slate-900 px-3 py-2 text-xs text-slate-300 outline-none"
            >
              <option value="ALL">All Statuses</option>
              <option value="active">Active</option>
              <option value="completed">Completed</option>
              <option value="cancelled">Cancelled</option>
            </select>

            {/* City Filter */}
            <select
              value={cityFilter}
              onChange={e => setCityFilter(e.target.value)}
              className="block rounded-xl border border-white/8 bg-slate-900 px-3 py-2 text-xs text-slate-300 outline-none"
            >
              <option value="ALL">All Cities</option>
              {uniqueCities.map(city => (
                <option key={city} value={city}>{city}</option>
              ))}
            </select>
          </div>

          {/* Export options */}
          <div className="flex gap-2">
            <SecondaryButton onClick={handleExportCSV} className="flex items-center gap-1.5 px-3 py-2 text-xs">
              <FileSpreadsheet className="h-3.5 w-3.5 text-emerald-400" /> Export CSV
            </SecondaryButton>
            <SecondaryButton onClick={handleExportPDF} className="flex items-center gap-1.5 px-3 py-2 text-xs">
              <FileText className="h-3.5 w-3.5 text-sky-400" /> Export PDF
            </SecondaryButton>
          </div>
        </Card>

        {/* Allocations Table */}
        {filteredAndSorted.length === 0 ? (
          <Card className="flex flex-col items-center justify-center p-16 text-center border-dashed border-white/10">
            <Calendar className="h-10 w-10 text-[rgb(var(--muted))] mb-4 animate-pulse" />
            <h4 className="font-semibold text-white">No historical matches</h4>
            <p className="mt-2 text-xs text-[rgb(var(--muted))]">
              No parking allocation records match the current filters.
            </p>
          </Card>
        ) : (
          <motion.div
            animate={{ opacity: 1, y: 0 }}
            initial={{ opacity: 0, y: 15 }}
            transition={{ duration: 0.3 }}
            className="overflow-x-auto rounded-[24px] border border-white/5 bg-slate-950/40"
          >
            <table className="w-full border-collapse text-left text-xs text-slate-300">
              <thead>
                <tr className="border-b border-white/5 bg-slate-900/50">
                  <th className="p-4 font-semibold text-slate-400">Session ID</th>
                  <th className="p-4 font-semibold text-slate-400">Owner Name</th>
                  <th className="p-4 font-semibold text-slate-400">Vehicle Plate</th>
                  <th className="p-4 font-semibold text-slate-400">Parking Facility</th>
                  <th className="p-4 font-semibold text-slate-400">Bay</th>
                  <th className="p-4 font-semibold text-slate-400 cursor-pointer" onClick={() => handleSort('allocated_at')}>
                    <div className="flex items-center gap-1">
                      Allocated At <ArrowUpDown className="h-3 w-3" />
                    </div>
                  </th>
                  <th className="p-4 font-semibold text-slate-400">Released At</th>
                  <th className="p-4 font-semibold text-slate-400">Status</th>
                  <th className="p-4 font-semibold text-slate-400 cursor-pointer" onClick={() => handleSort('parking_fee')}>
                    <div className="flex items-center gap-1">
                      Fee Paid <ArrowUpDown className="h-3 w-3" />
                    </div>
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {paginatedItems.map(item => (
                  <tr key={item.id} className="hover:bg-white/[0.01] transition-colors">
                    <td className="p-4 font-mono font-bold text-slate-400">{item.id.substring(4, 14)}</td>
                    <td className="p-4 text-white font-medium">{item.owner_name}</td>
                    <td className="p-4 font-mono text-slate-300">{item.license_plate}</td>
                    <td className="p-4">
                      <div className="font-semibold text-white">{item.lot_name}</div>
                      <div className="text-[10px] text-slate-400">{item.city}, {item.state}</div>
                    </td>
                    <td className="p-4 text-indigo-400 font-bold">{item.slot_code}</td>
                    <td className="p-4">
                      <div className="flex items-center gap-1.5">
                        <Clock className="h-3.5 w-3.5 text-indigo-400" />
                        {new Date(item.allocated_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </div>
                      <div className="text-[9px] text-slate-500 mt-0.5">{new Date(item.allocated_at).toLocaleDateString()}</div>
                    </td>
                    <td className="p-4">
                      {item.released_at ? (
                        <>
                          <div className="flex items-center gap-1.5">
                            <Clock className="h-3.5 w-3.5 text-sky-400" />
                            {new Date(item.released_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                          </div>
                          <div className="text-[9px] text-slate-500 mt-0.5">{new Date(item.released_at).toLocaleDateString()}</div>
                        </>
                      ) : (
                        <span className="text-slate-500">---</span>
                      )}
                    </td>
                    <td className="p-4">
                      <Badge variant={item.status === 'active' ? 'success' : item.status === 'cancelled' ? 'danger' : 'default'} className="capitalize">
                        {item.status}
                      </Badge>
                    </td>
                    <td className="p-4 font-bold text-white">
                      ₹{item.parking_fee.toFixed(0)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {/* Pagination Controls */}
            <div className="flex items-center justify-between border-t border-white/5 p-4 bg-slate-900/10">
              <span className="text-[10px] text-slate-500 font-medium">
                Showing {((currentPage - 1) * itemsPerPage) + 1} to {Math.min(currentPage * itemsPerPage, filteredAndSorted.length)} of {filteredAndSorted.length} sessions
              </span>
              <div className="flex gap-2">
                <button
                  disabled={currentPage === 1}
                  onClick={() => setCurrentPage(prev => prev - 1)}
                  className="p-1.5 rounded-lg border border-white/5 bg-slate-900 text-slate-300 hover:text-white transition disabled:opacity-30 disabled:cursor-not-allowed"
                >
                  <ChevronLeft className="h-4 w-4" />
                </button>
                <span className="flex items-center justify-center px-3 rounded-lg border border-indigo-500/20 bg-indigo-500/5 text-xs text-indigo-400 font-semibold">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  disabled={currentPage === totalPages}
                  onClick={() => setCurrentPage(prev => prev + 1)}
                  className="p-1.5 rounded-lg border border-white/5 bg-slate-900 text-slate-300 hover:text-white transition disabled:opacity-30 disabled:cursor-not-allowed"
                >
                  <ChevronRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </div>
    </AppLayout>
  );
}
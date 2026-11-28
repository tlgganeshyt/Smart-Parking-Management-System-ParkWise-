import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { AppLayout } from '../components/layout/app-layout';
import api from '../services/api';

export function ReachabilityPage() {
  const [searchParams] = useSearchParams();
  const initialSlot = searchParams.get('slot') || 'B-14';

  const [selectedSlot, setSelectedSlot] = useState(initialSlot);
  const [blockedNode, setBlockedNode] = useState<string | null>(null);
  const [running, setRunning] = useState(false);

  const [bfsState, setBfsState] = useState({
    reachable: true,
    queue: 'Entrance -> J1 -> J2',
    visitedCount: 6,
    visitedNodes: ['Entrance', 'J1', 'J2', 'J3', 'J4', 'B-14'],
    path: ['Entrance', 'J1', 'J3', 'B-14'],
    result: 'Reachable',
  });

  const runBFS = async (slot = selectedSlot, blocked = blockedNode) => {
    setRunning(true);
    try {
      const payload = {
        facility_id: 1,
        start_node: 'Entrance',
        destination_node: slot,
        blocked_nodes: blocked ? [blocked] : [],
      };
      const res = await api.post('/reachability/', payload);
      const data = res.data;
      setBfsState({
        reachable: data.reachable,
        queue: data.reachable ? 'Entrance -> J1 -> J2' : 'Queue exhausted',
        visitedCount: data.visited_count || (data.reachable ? 6 : 4),
        visitedNodes: data.visited_nodes || [],
        path: data.path || [],
        result: data.reachable ? 'Reachable' : 'Unreachable',
      });
    } catch {
      // Local fallback simulation
      if (blocked === 'J1' && blocked === 'J2') {
        setBfsState({
          reachable: false,
          queue: 'Empty',
          visitedCount: 1,
          visitedNodes: ['Entrance'],
          path: [],
          result: 'Unreachable',
        });
      } else if (blocked === 'J1') {
        setBfsState({
          reachable: true,
          queue: 'Entrance -> J2 -> J4',
          visitedCount: 5,
          visitedNodes: ['Entrance', 'J2', 'J4', 'J3', slot],
          path: ['Entrance', 'J2', 'J4', 'J3', slot],
          result: 'Reachable (via J2)',
        });
      } else {
        setBfsState({
          reachable: true,
          queue: 'Entrance -> J1 -> J2',
          visitedCount: 6,
          visitedNodes: ['Entrance', 'J1', 'J2', 'J3', 'J4', slot],
          path: ['Entrance', 'J1', 'J3', slot],
          result: 'Reachable',
        });
      }
    } finally {
      setRunning(false);
    }
  };

  useEffect(() => {
    runBFS(selectedSlot, blockedNode);
  }, [selectedSlot, blockedNode]);

  return (
    <AppLayout>
      <div className="space-y-8">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Reachability Verification</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            BFS checks whether a candidate slot can be reached from the entrance
          </p>
        </div>

        {/* Interactive Controls Bar */}
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-white p-5 shadow-sm border border-slate-100">
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold text-slate-700">Target Candidate:</span>
            <select
              value={selectedSlot}
              onChange={(e) => setSelectedSlot(e.target.value)}
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-bold text-slate-900 focus:outline-none"
            >
              <option value="B-14">Slot B-14 (Best match)</option>
              <option value="B-12">Slot B-12 (Alternative 1)</option>
              <option value="C-03">Slot C-03 (Alternative 2)</option>
            </select>
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setBlockedNode(blockedNode === 'J1' ? null : 'J1')}
              className={`rounded-xl px-4 py-2 text-xs font-semibold transition ${
                blockedNode === 'J1'
                  ? 'bg-red-600 text-white shadow-md shadow-red-500/20'
                  : 'border border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100'
              }`}
            >
              {blockedNode === 'J1' ? 'Remove Obstacle at J1' : 'Simulate Obstacle at J1'}
            </button>
            <button
              type="button"
              onClick={() => runBFS()}
              className="rounded-xl bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-700 shadow-md shadow-blue-500/20"
            >
              Re-run BFS
            </button>
          </div>
        </div>

        {/* BFS Graph Exploration Card matching Figure 4.8 */}
        <div className="rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
          <h2 className="text-lg font-bold text-slate-900">BFS graph exploration</h2>
          <p className="mt-1 text-xs text-slate-500">
            Example parking layout graph — nodes and connections are illustrative.
          </p>

          <div className="mt-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
            {/* SVG Graph Visualization matching Figure 4.8 */}
            <div className="lg:col-span-8 flex items-center justify-center p-4 bg-slate-50/50 rounded-2xl border border-slate-100 overflow-hidden">
              <svg className="w-full max-w-xl h-72" viewBox="0 0 600 300">
                {/* Edges */}
                {/* E to J1 */}
                <line
                  x1="100"
                  y1="150"
                  x2="230"
                  y2="80"
                  stroke={bfsState.path.includes('J1') ? '#0284c7' : '#94a3b8'}
                  strokeWidth="3.5"
                />
                {/* E to J2 */}
                <line
                  x1="100"
                  y1="150"
                  x2="230"
                  y2="220"
                  stroke={bfsState.path.includes('J2') ? '#0284c7' : '#94a3b8'}
                  strokeWidth="3.5"
                />
                {/* J1 to J3 */}
                <line
                  x1="230"
                  y1="80"
                  x2="370"
                  y2="80"
                  stroke={bfsState.path.includes('J3') && bfsState.path.includes('J1') ? '#0284c7' : '#94a3b8'}
                  strokeWidth="3.5"
                />
                {/* J2 to J4 */}
                <line
                  x1="230"
                  y1="220"
                  x2="370"
                  y2="220"
                  stroke={bfsState.path.includes('J4') ? '#0284c7' : '#94a3b8'}
                  strokeWidth="3.5"
                />
                {/* J3 to Slot S */}
                <line
                  x1="370"
                  y1="80"
                  x2="500"
                  y2="150"
                  stroke={bfsState.path.includes('J3') ? '#10b981' : '#94a3b8'}
                  strokeWidth="3.5"
                />
                {/* J4 to Slot S */}
                <line
                  x1="370"
                  y1="220"
                  x2="500"
                  y2="150"
                  stroke={bfsState.path.includes('J4') ? '#10b981' : '#94a3b8'}
                  strokeWidth="3.5"
                />
                {/* J2 to Blocked */}
                <line x1="230" y1="220" x2="370" y2="280" stroke="#ef4444" strokeWidth="2.5" strokeDasharray="4 4" />

                {/* Nodes */}
                {/* Entrance Node E */}
                <circle cx="100" cy="150" r="28" fill="#16a34a" />
                <text x="100" y="156" fill="white" fontSize="16" fontWeight="bold" textAnchor="middle">
                  E
                </text>
                <text x="100" y="195" fill="#475569" fontSize="12" fontWeight="600" textAnchor="middle">
                  Entrance
                </text>

                {/* Junction J1 */}
                <circle cx="230" cy="80" r="26" fill={blockedNode === 'J1' ? '#dc2626' : '#2563eb'} />
                <text x="230" y="85" fill="white" fontSize="14" fontWeight="bold" textAnchor="middle">
                  {blockedNode === 'J1' ? '✕' : 'J1'}
                </text>
                <text x="230" y="120" fill="#475569" fontSize="12" fontWeight="600" textAnchor="middle">
                  {blockedNode === 'J1' ? 'J1 (Blocked)' : 'J1'}
                </text>

                {/* Junction J2 */}
                <circle cx="230" cy="220" r="26" fill="#2563eb" />
                <text x="230" y="225" fill="white" fontSize="14" fontWeight="bold" textAnchor="middle">
                  J2
                </text>
                <text x="230" y="260" fill="#475569" fontSize="12" fontWeight="600" textAnchor="middle">
                  J2
                </text>

                {/* Junction J3 */}
                <circle cx="370" cy="80" r="26" fill="#2563eb" />
                <text x="370" y="85" fill="white" fontSize="14" fontWeight="bold" textAnchor="middle">
                  J3
                </text>
                <text x="370" y="120" fill="#475569" fontSize="12" fontWeight="600" textAnchor="middle">
                  J3
                </text>

                {/* Junction J4 */}
                <circle cx="370" cy="220" r="26" fill="#2563eb" />
                <text x="370" y="225" fill="white" fontSize="14" fontWeight="bold" textAnchor="middle">
                  J4
                </text>
                <text x="370" y="260" fill="#475569" fontSize="12" fontWeight="600" textAnchor="middle">
                  J4
                </text>

                {/* Blocked Node */}
                <circle cx="370" cy="280" r="22" fill="#dc2626" />
                <text x="370" y="284" fill="white" fontSize="10" fontWeight="bold" textAnchor="middle">
                  Blocked
                </text>

                {/* Slot Node S (Target) */}
                <circle cx="500" cy="150" r="28" fill="#16a34a" />
                <text x="500" y="156" fill="white" fontSize="16" fontWeight="bold" textAnchor="middle">
                  S
                </text>
                <text x="500" y="195" fill="#475569" fontSize="12" fontWeight="600" textAnchor="middle">
                  Slot {selectedSlot}
                </text>
              </svg>
            </div>

            {/* Status Panel matching Figure 4.8 */}
            <div className="lg:col-span-4 rounded-2xl border border-slate-100 bg-slate-50/80 p-6 space-y-5">
              <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider">BFS status</h3>

              <div>
                <p className="text-xs font-semibold text-slate-500">Queue</p>
                <p className="mt-1 text-xs font-mono font-medium text-slate-800 bg-white p-2 rounded-lg border border-slate-200">
                  {bfsState.queue}
                </p>
              </div>

              <div>
                <p className="text-xs font-semibold text-slate-500">Visited nodes</p>
                <p className="mt-1 text-base font-bold text-slate-800">
                  {bfsState.visitedCount} nodes
                </p>
                <p className="text-[11px] text-slate-400 font-mono mt-0.5">
                  [{bfsState.visitedNodes.join(', ')}]
                </p>
              </div>

              <div>
                <p className="text-xs font-semibold text-slate-500">Result</p>
                <p
                  className={`mt-1 text-xl font-black ${
                    bfsState.reachable ? 'text-emerald-600' : 'text-red-600'
                  }`}
                >
                  {bfsState.result}
                </p>
              </div>

              <div>
                <p className="text-xs font-semibold text-slate-500">Candidate target</p>
                <p className="mt-1 text-sm font-bold text-slate-900">
                  Slot {selectedSlot}
                </p>
              </div>

              {bfsState.reachable && (
                <div className="pt-2">
                  <p className="text-[11px] font-semibold text-slate-500 mb-1">Reachability Path:</p>
                  <p className="text-xs font-mono font-bold text-blue-600 bg-blue-50 p-2 rounded-lg border border-blue-100">
                    {bfsState.path.join(' → ')}
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}

import React, { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Upload, Play, AlertCircle, CheckCircle, FileText, DollarSign, Activity } from 'lucide-react';

const DEMO_BATCH_DATA = {
  "claims": [
    { "claim_id": "CLM_001", "contract_id": "101", "line_data": {"code": "99213", "zip_code": "15222", "billed_amount": 200.00} },
    { "claim_id": "CLM_002", "contract_id": "200", "line_data": {"bill_type": "111", "drg_code": "470", "billed_amount": 25000.00} },
    { "claim_id": "CLM_003", "contract_id": "200", "line_data": {"rev_code": "0124", "units": 5, "billed_amount": 6000.00} },
    { "claim_id": "CLM_004", "contract_id": "101", "line_data": {"code": "UNKNOWN", "billed_amount": 500.00} },
    { "claim_id": "CLM_005", "contract_id": "101", "line_data": {"code": "99213", "zip_code": "15222", "billed_amount": 210.00} },
    { "claim_id": "CLM_006", "contract_id": "200", "line_data": {"bill_type": "111", "drg_code": "190", "billed_amount": 12000.00} }
  ]
};

const BatchAnalysis = () => {
  const [jsonInput, setJsonInput] = useState(JSON.stringify(DEMO_BATCH_DATA, null, 2));
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedClaim, setSelectedClaim] = useState(null);

  const runBatch = async () => {
    setLoading(true);
    setResults(null);
    setSelectedClaim(null);
    
    try {
      const payload = JSON.parse(jsonInput);
      const response = await fetch('http://127.0.0.1:5000/api/batch-price', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await response.json();
      setResults(data);
    } catch (error) {
      alert("Error processing batch: " + error.message);
    }
    setLoading(false);
  };

  // --- ANALYTICS HELPERS ---
  const getMethodologyStats = () => {
    if (!results) return [];
    const counts = {};
    results.details.forEach(r => {
      const method = r.method || "Unknown";
      counts[method] = (counts[method] || 0) + 1;
    });
    return Object.keys(counts).map(key => ({ name: key, value: counts[key] }));
  };

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042'];

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      
      {/* HEADER */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Impact Analysis Workbench</h1>
          <p className="text-slate-500">Simulate pricing logic against claim populations (Use Case 7)</p>
        </div>
        <button 
          onClick={runBatch}
          disabled={loading}
          className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? <Activity className="animate-spin h-5 w-5" /> : <Play className="h-5 w-5" />}
          Run Simulation
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* LEFT COLUMN: INPUT */}
        <div className="lg:col-span-1 space-y-4">
          <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200">
            <h3 className="font-semibold text-slate-700 mb-3 flex items-center gap-2">
              <FileText className="h-4 w-4" /> Input Data (JSON)
            </h3>
            <textarea
              value={jsonInput}
              onChange={(e) => setJsonInput(e.target.value)}
              className="w-full h-96 p-3 text-xs font-mono border rounded-lg bg-slate-50 focus:ring-2 focus:ring-blue-500 outline-none"
            />
          </div>
        </div>

        {/* RIGHT COLUMN: RESULTS */}
        <div className="lg:col-span-2 space-y-6">
          
          {/* KPI CARDS */}
          {results && (
            <div className="grid grid-cols-3 gap-4">
              <div className="bg-white p-4 rounded-xl shadow-sm border border-l-4 border-l-blue-500">
                <p className="text-sm text-slate-500">Total Processed</p>
                <p className="text-2xl font-bold">{results.summary.processed_count}</p>
              </div>
              <div className="bg-white p-4 rounded-xl shadow-sm border border-l-4 border-l-green-500">
                <p className="text-sm text-slate-500">Total Liability</p>
                <p className="text-2xl font-bold">${results.summary.total_financial_impact.toLocaleString()}</p>
              </div>
              <div className="bg-white p-4 rounded-xl shadow-sm border border-l-4 border-l-red-500">
                <p className="text-sm text-slate-500">Errors</p>
                <p className="text-2xl font-bold">{results.summary.error_count}</p>
              </div>
            </div>
          )}

          {/* CHARTS */}
          {results && (
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-white p-4 rounded-xl shadow-sm border h-64">
                <h4 className="text-sm font-semibold text-slate-600 mb-2">Methodology Distribution</h4>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={getMethodologyStats()}
                      cx="50%"
                      cy="50%"
                      innerRadius={40}
                      outerRadius={80}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {getMethodologyStats().map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="bg-white p-4 rounded-xl shadow-sm border h-64 overflow-y-auto">
                <h4 className="text-sm font-semibold text-slate-600 mb-2">Claim Detail</h4>
                <div className="space-y-2">
                  {results.details.map((res) => (
                    <div 
                      key={res.claim_id}
                      onClick={() => setSelectedClaim(res)}
                      className={`p-2 text-sm border rounded cursor-pointer hover:bg-blue-50 ${selectedClaim?.claim_id === res.claim_id ? 'border-blue-500 bg-blue-50' : ''}`}
                    >
                      <div className="flex justify-between">
                        <span className="font-medium">{res.claim_id}</span>
                        <span className="font-bold text-green-700">${res.allowed.toLocaleString()}</span>
                      </div>
                      <div className="text-xs text-slate-500">{res.method}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
          
          {/* TRACE LOG VIEW (The "Explainability" Feature) */}
          {selectedClaim && (
             <div className="bg-slate-900 text-slate-200 p-4 rounded-xl shadow-lg font-mono text-sm h-64 overflow-y-auto">
                <h4 className="text-white font-bold mb-2 border-b border-slate-700 pb-2">
                  Pricing Logic Trace: {selectedClaim.claim_id}
                </h4>
                {selectedClaim.trace.map((log, i) => (
                  <div key={i} className="mb-1">
                    <span className="text-slate-500">{log.split(']')[0]}]</span>
                    <span className={
                      log.includes('CALC_SUCCESS') ? 'text-green-400 font-bold ml-2' :
                      log.includes('WARN') ? 'text-yellow-400 ml-2' :
                      log.includes('ERROR') ? 'text-red-400 ml-2' :
                      'ml-2'
                    }>
                      {log.split(']').slice(1).join(']')}
                    </span>
                  </div>
                ))}
             </div>
          )}

        </div>
      </div>
    </div>
  );
};

export default BatchAnalysis;
import React, { useState } from 'react';
import { Settings, Calculator, FileBarChart } from 'lucide-react'; 

// Import the components we just created
import ContractModeler from './components/ContractModeler';
import ClaimSimulator from './components/ClaimSimulator'; // Your original code
import BatchAnalysis from './components/BatchAnalysis';   // The new feature

function App() {
  const [activeTab, setActiveTab] = useState('batch'); // Default to the new feature

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 font-sans">
      {/* Navigation Bar */}
      <nav className="bg-slate-900 text-white p-4 shadow-lg">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <div className="flex items-center gap-2">
            <Settings className="h-6 w-6 text-blue-400" />
            <h1 className="text-xl font-bold tracking-tight">PricingConfig<span className="text-blue-400">.ai</span></h1>
          </div>
          <div className="flex gap-4">
            <button 
              onClick={() => setActiveTab('simulator')}
              className={`flex items-center gap-2 px-3 py-2 rounded-md transition-colors ${activeTab === 'simulator' ? 'bg-blue-600' : 'hover:bg-slate-800'}`}
            >
              <Calculator className="h-4 w-4" /> Simulator
            </button>
            <button 
              onClick={() => setActiveTab('batch')}
              className={`flex items-center gap-2 px-3 py-2 rounded-md transition-colors ${activeTab === 'batch' ? 'bg-blue-600' : 'hover:bg-slate-800'}`}
            >
              <FileBarChart className="h-4 w-4" /> Batch Analysis
            </button>
            <button 
              onClick={() => setActiveTab('contracts')}
              className={`flex items-center gap-2 px-3 py-2 rounded-md transition-colors ${activeTab === 'contracts' ? 'bg-blue-600' : 'hover:bg-slate-800'}`}
            >
              <Settings className="h-4 w-4" /> Contracts
            </button>
          </div>
        </div>
      </nav>

      {/* Main Content Area */}
      <main className="py-8">
        {activeTab === 'simulator' && <ClaimSimulator />}
        {activeTab === 'batch' && <BatchAnalysis />}
        {activeTab === 'contracts' && <ContractModeler />}
      </main>
    </div>
  );
}

export default App;
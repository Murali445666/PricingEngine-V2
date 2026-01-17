import { useState, useEffect } from 'react'
import './App.css'

function App() {
  // --- STATE MANAGEMENT ---
  const [contracts, setContracts] = useState([])
  const [contractLines, setContractLines] = useState([]) // The "Parameter Grid" data
  const [editingLine, setEditingLine] = useState(null)   // Which line is being edited?
  const [editValue, setEditValue] = useState('')         // The new value being typed

  const [formData, setFormData] = useState({
    contract_id: '',
    code: '99213',           
    rev_code: '0450',       
    billed_amount: 150.00    
  })

  const [result, setResult] = useState(null)
  const [statusMsg, setStatusMsg] = useState(null)

  // 1. Load Contract List on Startup
  useEffect(() => {
    fetch('/api/contracts')
      .then(res => res.json())
      .then(data => {
        setContracts(data)
        if (data.length > 0) handleContractSelect(data[0].contract_id)
      })
      .catch(err => console.error("Error fetching contracts:", err))
  }, [])

  // 2. Handle Contract Selection (Fetch Parameters)
  const handleContractSelect = (id) => {
    setFormData(prev => ({ ...prev, contract_id: id }))
    // Fetch the specific rules/lines for this contract
    fetch(`/api/contracts/${id}`)
      .then(res => res.json())
      .then(data => setContractLines(data.lines || []))
      .catch(err => console.error("Error fetching lines:", err))
  }

  // 3. Save Parameter Changes (The new PUT endpoint)
  const saveParameter = (lineId) => {
    fetch(`/api/contract_lines/${lineId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ percentage: parseFloat(editValue) })
    })
    .then(res => {
      if (!res.ok) throw new Error("Failed to save")
      return res.json()
    })
    .then(() => {
      // Refresh the list to show saved data
      handleContractSelect(formData.contract_id)
      setEditingLine(null)
      setStatusMsg("Parameter updated! Try simulating again.")
      setTimeout(() => setStatusMsg(null), 3000)
    })
    .catch(err => alert(err.message))
  }

  // 4. Run Simulation
  const handleSimulate = (e) => {
    e.preventDefault()
    setResult(null)

    const payload = {
      contract_id: formData.contract_id,
      claim_line: {
        code: formData.code,
        rev_code: formData.rev_code,
        billed_amount: parseFloat(formData.billed_amount),
        line_number: 1
      }
    }

    fetch('/api/price', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(data => setResult(data))
    .catch(err => console.error(err))
  }

  return (
    <div className="container" style={{ padding: '20px', maxWidth: '1000px', margin: '0 auto', fontFamily: 'Arial, sans-serif' }}>
      <h1>Pricing Engine V2 <span style={{fontSize: '0.5em', color: '#888'}}>Phase 1 MVP</span></h1>
      
      {/* SECTION 1: CONTRACT SELECTION */}
      <div style={{ marginBottom: '30px', padding: '15px', background: '#eef', borderRadius: '8px' }}>
        <label><strong>Active Contract: </strong></label>
        <select 
          value={formData.contract_id} 
          onChange={(e) => handleContractSelect(e.target.value)}
          style={{ padding: '8px', width: '300px' }}
        >
          {contracts.map(c => (
            <option key={c.contract_id} value={c.contract_id}>{c.name}</option>
          ))}
        </select>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '30px' }}>
        
        {/* SECTION 2: PARAMETER MANAGEMENT GRID (PRD 11.4) */}
        <div>
          <h3>Parameter Management</h3>
          <p style={{fontSize: '0.9em', color: '#666'}}>Edit the "knobs" below to change pricing behavior.</p>
          
          <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '10px' }}>
            <thead>
              <tr style={{ background: '#f4f4f4', textAlign: 'left' }}>
                <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>Rule Type</th>
                <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>Code Range</th>
                <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>Rate (%)</th>
                <th style={{ padding: '8px', borderBottom: '2px solid #ddd' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {contractLines.map(line => (
                <tr key={line.line_id} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={{ padding: '8px' }}>{line.payment_method}</td>
                  <td style={{ padding: '8px' }}>{line.code_range_start || 'ALL'}</td>
                  
                  {/* EDITABLE CELL */}
                  <td style={{ padding: '8px' }}>
                    {editingLine === line.line_id ? (
                      <input 
                        type="number" 
                        value={editValue} 
                        onChange={(e) => setEditValue(e.target.value)}
                        style={{ width: '60px' }}
                      />
                    ) : (
                      <strong>{line.percentage}%</strong>
                    )}
                  </td>

                  <td style={{ padding: '8px' }}>
                    {editingLine === line.line_id ? (
                      <button onClick={() => saveParameter(line.line_id)} style={{ cursor: 'pointer', background: '#28a745', color: '#fff', border: 'none', padding: '5px 10px', borderRadius: '4px' }}>Save</button>
                    ) : (
                      <button onClick={() => { setEditingLine(line.line_id); setEditValue(line.percentage); }} style={{ cursor: 'pointer', background: '#007bff', color: '#fff', border: 'none', padding: '5px 10px', borderRadius: '4px' }}>Edit</button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {statusMsg && <div style={{ marginTop: '10px', color: 'green', fontWeight: 'bold' }}>{statusMsg}</div>}
        </div>

        {/* SECTION 3: CLAIM SIMULATION */}
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px', background: '#fafafa' }}>
          <h3>Claim Simulation</h3>
          <form onSubmit={handleSimulate} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <label>Service Code: <input type="text" name="code" value={formData.code} onChange={(e) => setFormData({...formData, code: e.target.value})} style={{width: '100%', padding: '5px'}} /></label>
            <label>Revenue Code: <input type="text" name="rev_code" value={formData.rev_code} onChange={(e) => setFormData({...formData, rev_code: e.target.value})} style={{width: '100%', padding: '5px'}} /></label>
            <label>Billed Amount ($): <input type="number" name="billed_amount" value={formData.billed_amount} onChange={(e) => setFormData({...formData, billed_amount: e.target.value})} style={{width: '100%', padding: '5px'}} /></label>
            <button type="submit" style={{ marginTop: '10px', padding: '10px', background: '#646cff', color: '#fff', border: 'none', cursor: 'pointer' }}>Simulate Price</button>
          </form>

          {result && (
            <div style={{ marginTop: '20px', padding: '15px', background: '#fff', border: '1px solid #ddd', borderRadius: '4px' }}>
              <div style={{ fontSize: '1.8em', color: '#28a745', fontWeight: 'bold' }}>${result.allowed_amount}</div>
              <p style={{ margin: '5px 0' }}><strong>Method:</strong> {result.pricing_method}</p>
              <hr/>
              <small><strong>Audit Log:</strong></small>
              <ul style={{ paddingLeft: '20px', fontSize: '0.85em', color: '#555', maxHeight: '150px', overflowY: 'auto' }}>
                {result.logs && result.logs.map((log, i) => <li key={i}>{log}</li>)}
              </ul>
            </div>
          )}
        </div>

      </div>
    </div>
  )
}

export default App
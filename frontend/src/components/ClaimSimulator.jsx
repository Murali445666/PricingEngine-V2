import { useState, useEffect } from 'react';

const ClaimSimulator = () => {
  // --- STATE ---
  const [contracts, setContracts] = useState([])
  const [activeContract, setActiveContract] = useState(null)
  
  // Simulation Inputs
  const [formData, setFormData] = useState({
    contract_id: '',
    code: '99213',           
    rev_code: '0450',
    zip_code: '15222', // Default to Pittsburgh (Urban)
    billed_amount: 150.00    
  })

  const [result, setResult] = useState(null)
  const [editParam, setEditParam] = useState(null) // { id, value }

  // 1. Load Contracts
  useEffect(() => {
    fetch('http://127.0.0.1:5000/api/contracts') // Ensure full URL for safety
      .then(res => res.json())
      .then(data => {
        setContracts(data)
        if (data.length > 0) loadContractDetails(data[0].contract_id)
      })
  }, [])

  // 2. Load Hierarchy (Sections -> Policies)
  const loadContractDetails = (id) => {
    setFormData(prev => ({ ...prev, contract_id: id }))
    fetch(`http://127.0.0.1:5000/api/contracts/${id}`)
      .then(res => res.json())
      .then(data => setActiveContract(data))
  }

  // 3. Save Parameter
  const saveParameter = (paramId) => {
    fetch(`http://127.0.0.1:5000/api/parameters/${paramId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ value: editParam.value })
    })
    .then(res => res.json())
    .then(() => {
      setEditParam(null)
      loadContractDetails(formData.contract_id) // Refresh UI
    })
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
        zip_code: formData.zip_code, // Sending Zip to check Scope!
        billed_amount: parseFloat(formData.billed_amount)
      }
    }

    fetch('http://127.0.0.1:5000/api/price', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(data => setResult(data))
  }

  return (
    <div className="container" style={{ padding: '20px', maxWidth: '1200px', margin: '0 auto', fontFamily: 'Arial, sans-serif' }}>
      
      <header style={{ marginBottom: '30px', borderBottom: '2px solid #eee', paddingBottom: '10px' }}>
        <h2>Quick Simulator</h2>
        
        <label><strong>Active Contract: </strong></label>
        <select 
          value={formData.contract_id} 
          onChange={(e) => loadContractDetails(e.target.value)}
          style={{ padding: '8px', marginLeft: '10px' }}
        >
          {contracts.map(c => <option key={c.contract_id} value={c.contract_id}>{c.name}</option>)}
        </select>
      </header>

      <div style={{ display: 'grid', gridTemplateColumns: '1.5fr 1fr', gap: '30px' }}>
        
        {/* LEFT COL: POLICY HIERARCHY */}
        <div>
          <h3>Contract Sections (Execution Order)</h3>
          {activeContract ? activeContract.sections.map(section => (
            <div key={section.section_id} style={{ 
              border: '1px solid #ddd', borderRadius: '8px', marginBottom: '15px', padding: '15px',
              backgroundColor: section.priority === 1 ? '#f9fff9' : '#fff'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h4 style={{ margin: 0 }}>{section.priority}. {section.name}</h4>
                <span style={{ fontSize: '0.8em', background: '#eee', padding: '3px 8px', borderRadius: '4px' }}>
                  Logic: {section.interaction}
                </span>
              </div>
              
              <div style={{ marginTop: '10px', fontSize: '0.9em', color: '#555' }}>
                <strong>Scope:</strong> {Object.keys(section.scope).length === 0 ? "Global (Matches All)" : JSON.stringify(section.scope)}
              </div>

              {/* PARAMETER EDITOR */}
              <div style={{ marginTop: '10px', padding: '10px', background: '#fafafa', borderTop: '1px solid #eee' }}>
                <strong>Strategy:</strong> {section.policy.type}
                <div style={{ marginTop: '5px' }}>
                  {section.policy.params.map(p => (
                    <div key={p.param_id} style={{ display: 'flex', alignItems: 'center', gap: '10px', marginTop: '5px' }}>
                      <span style={{ minWidth: '100px' }}>{p.key}:</span>
                      {editParam && editParam.id === p.param_id ? (
                        <>
                          <input 
                            value={editParam.value} 
                            onChange={(e) => setEditParam({...editParam, value: e.target.value})}
                            style={{ width: '80px' }} 
                          />
                          <button onClick={() => saveParameter(p.param_id)} style={{background: 'green', color: 'white', border: 'none', padding: '4px'}}>Save</button>
                          <button onClick={() => setEditParam(null)} style={{background: '#ccc', border: 'none', padding: '4px'}}>X</button>
                        </>
                      ) : (
                        <>
                          <span style={{ fontWeight: 'bold' }}>{p.value}</span>
                          <button 
                            onClick={() => setEditParam({id: p.param_id, value: p.value})}
                            style={{ fontSize: '0.7em', color: 'blue', background: 'none', border: 'none', cursor: 'pointer', textDecoration: 'underline' }}
                          >
                            Edit
                          </button>
                        </>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )) : <p>Loading rules...</p>}
        </div>

        {/* RIGHT COL: SIMULATOR */}
        <div style={{ background: '#f8f9fa', padding: '20px', borderRadius: '8px', height: 'fit-content' }}>
          <h3>Claim Simulator</h3>
          <form onSubmit={handleSimulate} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <label>Service Code (CPT): <input type="text" value={formData.code} onChange={(e) => setFormData({...formData, code: e.target.value})} style={{width: '100%'}} /></label>
            <label>Revenue Code: <input type="text" value={formData.rev_code} onChange={(e) => setFormData({...formData, rev_code: e.target.value})} style={{width: '100%'}} /></label>
            
            {/* NEW FIELD: ZIP CODE */}
            <label style={{ color: '#d63384', fontWeight: 'bold' }}>
              Facility Zip Code: 
              <input type="text" value={formData.zip_code} onChange={(e) => setFormData({...formData, zip_code: e.target.value})} style={{width: '100%', borderColor: '#d63384'}} />
              <small style={{ fontWeight: 'normal', color: '#666' }}> (Try "15222" vs "16001")</small>
            </label>

            <label>Billed Amount: <input type="number" value={formData.billed_amount} onChange={(e) => setFormData({...formData, billed_amount: e.target.value})} style={{width: '100%'}} /></label>

            <button type="submit" style={{ marginTop: '10px', padding: '10px', background: '#007bff', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>
              Calculate Price
            </button>
          </form>

          {/* RESULTS AREA */}
          {result && (
            <div style={{ marginTop: '20px', background: 'white', padding: '15px', borderRadius: '8px', border: '1px solid #ddd' }}>
              <div style={{ fontSize: '2em', color: '#28a745', fontWeight: 'bold', textAlign: 'center' }}>
                ${result.allowed_amount}
              </div>
              
              <hr />
              <h4>Pricing Waterfall Trace:</h4>
              <ul style={{ paddingLeft: '20px', fontSize: '0.85em', color: '#444', maxHeight: '300px', overflowY: 'auto' }}>
                {result.logs.map((log, i) => (
                  <li key={i} style={{ marginBottom: '5px', listStyle: 'none' }}>
                    {log.includes('UPDATE') ? <strong>{log}</strong> : log}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default ClaimSimulator;
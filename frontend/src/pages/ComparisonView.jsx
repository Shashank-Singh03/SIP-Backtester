import { useState } from 'react'

function ComparisonView({ funds, onSubmit, result, loading }) {
    const [formData, setFormData] = useState({
        fund_id: '',
        sip_amount: 10000,
        frequency: 'monthly',
        start_date: '2019-01-01',
        end_date: '2024-01-01',
        tax_slab: 30
    })

    const handleChange = (e) => {
        const { name, value } = e.target
        setFormData(prev => ({ ...prev, [name]: value }))
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        onSubmit(formData)
    }

    const formatCurrency = (value) => {
        return new Intl.NumberFormat('en-IN', {
            style: 'currency',
            currency: 'INR',
            maximumFractionDigits: 0
        }).format(value)
    }

    return (
        <>
            <div className="card">
                <div className="card-header">
                    <div className="card-icon">⚖️</div>
                    <h2 className="card-title">Compare MF vs Fixed Deposit</h2>
                </div>

                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label className="form-label">Select Mutual Fund</label>
                        <select
                            name="fund_id"
                            className="form-select"
                            value={formData.fund_id}
                            onChange={handleChange}
                            required
                        >
                            <option value="">-- Select a Fund --</option>
                            {funds.map(fund => (
                                <option key={fund.fund_id} value={fund.fund_id}>
                                    {fund.fund_name} ({fund.fund_type})
                                </option>
                            ))}
                        </select>
                    </div>

                    <div className="form-row">
                        <div className="form-group">
                            <label className="form-label">SIP Amount (₹)</label>
                            <input
                                type="number"
                                name="sip_amount"
                                className="form-input"
                                value={formData.sip_amount}
                                onChange={handleChange}
                                min="500"
                                required
                            />
                        </div>
                        <div className="form-group">
                            <label className="form-label">Frequency</label>
                            <select name="frequency" className="form-select" value={formData.frequency} onChange={handleChange}>
                                <option value="monthly">Monthly</option>
                                <option value="weekly">Weekly</option>
                                <option value="quarterly">Quarterly</option>
                            </select>
                        </div>
                    </div>

                    <div className="form-row">
                        <div className="form-group">
                            <label className="form-label">Start Date</label>
                            <input type="date" name="start_date" className="form-input" value={formData.start_date} onChange={handleChange} required />
                        </div>
                        <div className="form-group">
                            <label className="form-label">End Date</label>
                            <input type="date" name="end_date" className="form-input" value={formData.end_date} onChange={handleChange} required />
                        </div>
                    </div>

                    <button type="submit" className="btn btn-primary btn-full" disabled={loading || !formData.fund_id}>
                        {loading ? 'Comparing...' : '⚖️ Compare Returns'}
                    </button>
                </form>
            </div>

            {result && (
                <div className="card">
                    <h3 style={{ marginBottom: '1.5rem', textAlign: 'center' }}>
                        Post-Tax Returns Comparison
                    </h3>

                    <div className="comparison-grid">
                        <div className="comparison-card mf">
                            <div className="comparison-title">📈 Mutual Fund</div>
                            <div className="comparison-value">{formatCurrency(result.simulation.post_tax_value)}</div>
                            <div style={{ marginTop: '0.5rem', color: 'var(--gray-600)' }}>
                                CAGR: {result.simulation.post_tax_cagr.toFixed(2)}%
                            </div>
                        </div>

                        <div className="comparison-card fd">
                            <div className="comparison-title">🏦 Fixed Deposit</div>
                            <div className="comparison-value">{formatCurrency(result.fd_comparison.fd_post_tax_value)}</div>
                            <div style={{ marginTop: '0.5rem', color: 'var(--gray-600)' }}>
                                Rate: {result.fd_comparison.fd_rate}% p.a.
                            </div>
                        </div>
                    </div>

                    <div className={`suggestion-box ${result.fd_comparison.mf_advantage > 0 ? '' : 'warning'}`} style={{ marginTop: '1.5rem' }}>
                        <strong>
                            {result.fd_comparison.mf_advantage > 0 ? '✅ MF Advantage: ' : '⚠️ FD Advantage: '}
                        </strong>
                        {formatCurrency(Math.abs(result.fd_comparison.mf_advantage))}
                        ({Math.abs(result.fd_comparison.mf_advantage_pct).toFixed(2)}%)
                    </div>
                </div>
            )}
        </>
    )
}

export default ComparisonView

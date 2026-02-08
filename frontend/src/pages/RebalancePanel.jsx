import { useState } from 'react'

const HORIZONS = [
    { value: 'short', label: 'Short-term (< 3 years)', equity: 20, debt: 80 },
    { value: 'medium', label: 'Medium-term (3-7 years)', equity: 50, debt: 50 },
    { value: 'long', label: 'Long-term (> 7 years)', equity: 80, debt: 20 }
]

function RebalancePanel() {
    const [formData, setFormData] = useState({
        goal_horizon: 'medium',
        equity_pct: 60,
        debt_pct: 40,
        portfolio_value: 1000000,
        risk_tolerance: 'moderate'
    })
    const [result, setResult] = useState(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)

    const handleChange = (e) => {
        const { name, value } = e.target

        if (name === 'equity_pct') {
            const equity = Math.min(100, Math.max(0, Number(value)))
            setFormData(prev => ({ ...prev, equity_pct: equity, debt_pct: 100 - equity }))
        } else if (name === 'debt_pct') {
            const debt = Math.min(100, Math.max(0, Number(value)))
            setFormData(prev => ({ ...prev, debt_pct: debt, equity_pct: 100 - debt }))
        } else {
            setFormData(prev => ({ ...prev, [name]: value }))
        }
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true)
        setError(null)

        try {
            const response = await fetch('/api/rebalance', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    goal_horizon: formData.goal_horizon,
                    current_allocation: {
                        equity_pct: formData.equity_pct,
                        debt_pct: formData.debt_pct
                    },
                    portfolio_value: Number(formData.portfolio_value),
                    risk_tolerance: formData.risk_tolerance
                })
            })

            if (!response.ok) throw new Error('Failed to get suggestion')
            setResult(await response.json())
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    const formatCurrency = (v) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(v)

    return (
        <>
            <div className="card">
                <div className="card-header">
                    <div className="card-icon">🎯</div>
                    <h2 className="card-title">Portfolio Rebalance Advisor</h2>
                </div>

                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label className="form-label">Investment Goal Horizon</label>
                        <select name="goal_horizon" className="form-select" value={formData.goal_horizon} onChange={handleChange}>
                            {HORIZONS.map(h => (
                                <option key={h.value} value={h.value}>{h.label}</option>
                            ))}
                        </select>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Portfolio Value (₹)</label>
                        <input type="number" name="portfolio_value" className="form-input" value={formData.portfolio_value} onChange={handleChange} min="1000" required />
                    </div>

                    <div className="form-group">
                        <label className="form-label">Current Allocation</label>
                        <div className="allocation-bar">
                            <div className="allocation-equity" style={{ width: `${formData.equity_pct}%` }}></div>
                            <div className="allocation-debt" style={{ width: `${formData.debt_pct}%` }}></div>
                        </div>
                        <div className="allocation-labels">
                            <span>Equity: {formData.equity_pct}%</span>
                            <span>Debt: {formData.debt_pct}%</span>
                        </div>
                    </div>

                    <div className="form-row">
                        <div className="form-group">
                            <label className="form-label">Equity %</label>
                            <input type="number" name="equity_pct" className="form-input" value={formData.equity_pct} onChange={handleChange} min="0" max="100" />
                        </div>
                        <div className="form-group">
                            <label className="form-label">Debt %</label>
                            <input type="number" name="debt_pct" className="form-input" value={formData.debt_pct} onChange={handleChange} min="0" max="100" />
                        </div>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Risk Tolerance</label>
                        <select name="risk_tolerance" className="form-select" value={formData.risk_tolerance} onChange={handleChange}>
                            <option value="low">Low (Rebalance at 3% drift)</option>
                            <option value="moderate">Moderate (Rebalance at 5% drift)</option>
                            <option value="high">High (Rebalance at 10% drift)</option>
                        </select>
                    </div>

                    <button type="submit" className="btn btn-primary btn-full" disabled={loading}>
                        {loading ? 'Analyzing...' : '🎯 Get Suggestion'}
                    </button>
                </form>

                {error && <div className="error-box" style={{ marginTop: '1rem' }}>⚠️ {error}</div>}
            </div>

            {result && (
                <div className="card">
                    <h3 style={{ marginBottom: '1rem' }}>📋 Rebalance Suggestion</h3>

                    <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                        <div style={{ flex: 1, padding: '1rem', background: 'var(--gray-50)', borderRadius: '0.5rem' }}>
                            <div style={{ fontSize: '0.75rem', color: 'var(--gray-500)', marginBottom: '0.25rem' }}>Current</div>
                            <div style={{ fontWeight: 600 }}>E: {result.current_allocation.equity_pct}% / D: {result.current_allocation.debt_pct}%</div>
                        </div>
                        <div style={{ flex: 1, padding: '1rem', background: 'var(--primary-50)', borderRadius: '0.5rem' }}>
                            <div style={{ fontSize: '0.75rem', color: 'var(--gray-500)', marginBottom: '0.25rem' }}>Target</div>
                            <div style={{ fontWeight: 600, color: 'var(--primary-600)' }}>E: {result.target_allocation.equity_pct}% / D: {result.target_allocation.debt_pct}%</div>
                        </div>
                    </div>

                    <div className={`suggestion-box ${result.needs_rebalance ? 'warning' : ''}`}>
                        {result.needs_rebalance ? (
                            <>
                                <strong>⚠️ Rebalancing Recommended</strong>
                                <div style={{ marginTop: '0.5rem' }}>
                                    <div>Equity: {result.equity_amount_change > 0 ? 'Buy' : 'Sell'} {formatCurrency(Math.abs(result.equity_amount_change))}</div>
                                    <div>Debt: {result.debt_amount_change > 0 ? 'Buy' : 'Sell'} {formatCurrency(Math.abs(result.debt_amount_change))}</div>
                                </div>
                            </>
                        ) : (
                            <strong>✅ No Rebalancing Needed</strong>
                        )}
                        <p style={{ marginTop: '0.5rem', fontSize: '0.875rem' }}>{result.rationale}</p>
                    </div>
                </div>
            )}
        </>
    )
}

export default RebalancePanel

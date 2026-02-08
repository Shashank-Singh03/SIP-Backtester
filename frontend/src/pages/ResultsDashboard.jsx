function ResultsDashboard({ result }) {
    if (!result) return null

    const formatCurrency = (value) => {
        return new Intl.NumberFormat('en-IN', {
            style: 'currency',
            currency: 'INR',
            maximumFractionDigits: 0
        }).format(value)
    }

    const formatPercent = (value) => {
        return `${value >= 0 ? '+' : ''}${value.toFixed(2)}%`
    }

    return (
        <div className="card">
            <div className="card-header">
                <div className="card-icon">💰</div>
                <h2 className="card-title">Investment Results - {result.fund_name}</h2>
            </div>

            <div className="results-grid">
                <div className="result-item">
                    <div className="result-label">Total Invested</div>
                    <div className="result-value">{formatCurrency(result.total_invested)}</div>
                    <div className="result-subtext">{result.num_installments} installments</div>
                </div>

                <div className="result-item">
                    <div className="result-label">Current Value</div>
                    <div className="result-value">{formatCurrency(result.current_value)}</div>
                    <div className="result-subtext">Pre-tax</div>
                </div>

                <div className="result-item">
                    <div className="result-label">Absolute Returns</div>
                    <div className={`result-value ${result.absolute_returns >= 0 ? 'positive' : 'negative'}`}>
                        {formatCurrency(result.absolute_returns)}
                    </div>
                    <div className="result-subtext">{formatPercent(result.absolute_returns_pct)}</div>
                </div>

                <div className="result-item">
                    <div className="result-label">CAGR</div>
                    <div className={`result-value ${result.cagr >= 0 ? 'positive' : 'negative'}`}>
                        {formatPercent(result.cagr)}
                    </div>
                    <div className="result-subtext">Compound Annual</div>
                </div>

                <div className="result-item">
                    <div className="result-label">XIRR</div>
                    <div className={`result-value ${result.xirr >= 0 ? 'positive' : 'negative'}`}>
                        {formatPercent(result.xirr)}
                    </div>
                    <div className="result-subtext">Effective Return</div>
                </div>

                <div className="result-item">
                    <div className="result-label">Volatility</div>
                    <div className="result-value">{result.volatility.toFixed(2)}%</div>
                    <div className="result-subtext">Annualized Std Dev</div>
                </div>
            </div>

            <div style={{ marginTop: '1.5rem' }}>
                <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', color: 'var(--gray-700)' }}>
                    📋 Post-Tax Analysis ({result.fund_type} fund)
                </h3>

                <div className="results-grid">
                    <div className="result-item">
                        <div className="result-label">Post-Tax Value</div>
                        <div className="result-value">{formatCurrency(result.post_tax_value)}</div>
                    </div>

                    <div className="result-item">
                        <div className="result-label">Tax Liability</div>
                        <div className="result-value" style={{ color: 'var(--danger-600)' }}>
                            {formatCurrency(result.tax_liability)}
                        </div>
                    </div>

                    <div className="result-item">
                        <div className="result-label">Post-Tax CAGR</div>
                        <div className={`result-value ${result.post_tax_cagr >= 0 ? 'positive' : 'negative'}`}>
                            {formatPercent(result.post_tax_cagr)}
                        </div>
                    </div>

                    <div className="result-item">
                        <div className="result-label">Expense Drag</div>
                        <div className="result-value" style={{ fontSize: '1.25rem' }}>
                            {formatCurrency(result.expense_ratio_drag)}
                        </div>
                        <div className="result-subtext">Estimated total</div>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default ResultsDashboard

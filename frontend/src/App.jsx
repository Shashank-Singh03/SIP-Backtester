import { useState, useEffect } from 'react'
import InputForm from './pages/InputForm'
import ResultsDashboard from './pages/ResultsDashboard'
import ComparisonView from './pages/ComparisonView'
import RebalancePanel from './pages/RebalancePanel'
import './App.css'

const TABS = [
    { id: 'calculator', label: '📊 SIP Calculator' },
    { id: 'comparison', label: '⚖️ MF vs FD' },
    { id: 'rebalance', label: '🎯 Rebalance' }
]

function App() {
    const [activeTab, setActiveTab] = useState('calculator')
    const [funds, setFunds] = useState([])
    const [simulationResult, setSimulationResult] = useState(null)
    const [comparisonResult, setComparisonResult] = useState(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)

    // Fetch available funds on mount
    useEffect(() => {
        fetchFunds()
    }, [])

    const fetchFunds = async () => {
        try {
            const response = await fetch('/api/funds')
            if (!response.ok) throw new Error('Failed to fetch funds')
            const data = await response.json()
            setFunds(data.funds)
        } catch (err) {
            console.error('Error fetching funds:', err)
            setError('Failed to load funds. Make sure the backend is running.')
        }
    }

    const runSimulation = async (formData) => {
        setLoading(true)
        setError(null)

        try {
            const response = await fetch('/api/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            })

            if (!response.ok) {
                const err = await response.json()
                throw new Error(err.detail || 'Simulation failed')
            }

            const result = await response.json()
            setSimulationResult(result)
            return result
        } catch (err) {
            setError(err.message)
            return null
        } finally {
            setLoading(false)
        }
    }

    const runComparison = async (formData) => {
        setLoading(true)
        setError(null)

        try {
            const response = await fetch('/api/compare', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            })

            if (!response.ok) {
                const err = await response.json()
                throw new Error(err.detail || 'Comparison failed')
            }

            const result = await response.json()
            setComparisonResult(result)
            return result
        } catch (err) {
            setError(err.message)
            return null
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="app-container">
            <header className="app-header">
                <h1>SIP Backtester</h1>
                <p>Analyze historical SIP returns for Indian mutual funds</p>
            </header>

            <nav className="nav-tabs">
                {TABS.map(tab => (
                    <button
                        key={tab.id}
                        className={`nav-tab ${activeTab === tab.id ? 'active' : ''}`}
                        onClick={() => setActiveTab(tab.id)}
                    >
                        {tab.label}
                    </button>
                ))}
            </nav>

            {error && (
                <div className="error-box">
                    ⚠️ {error}
                </div>
            )}

            {activeTab === 'calculator' && (
                <>
                    <InputForm
                        funds={funds}
                        onSubmit={runSimulation}
                        loading={loading}
                    />
                    {simulationResult && (
                        <ResultsDashboard result={simulationResult} />
                    )}
                </>
            )}

            {activeTab === 'comparison' && (
                <ComparisonView
                    funds={funds}
                    onSubmit={runComparison}
                    result={comparisonResult}
                    loading={loading}
                />
            )}

            {activeTab === 'rebalance' && (
                <RebalancePanel />
            )}

            <div className="disclaimer">
                ⚠️ <strong>Disclaimer:</strong> This is an educational tool for historical analysis only.
                Past performance does not guarantee future returns. Consult a financial advisor before investing.
            </div>
        </div>
    )
}

export default App

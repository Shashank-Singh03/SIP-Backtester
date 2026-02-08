import { useState } from 'react'

function InputForm({ funds, onSubmit, loading }) {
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
        setFormData(prev => ({
            ...prev,
            [name]: value
        }))
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        onSubmit(formData)
    }

    return (
        <div className="card">
            <div className="card-header">
                <div className="card-icon">📈</div>
                <h2 className="card-title">SIP Investment Details</h2>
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
                            max="10000000"
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">Frequency</label>
                        <select
                            name="frequency"
                            className="form-select"
                            value={formData.frequency}
                            onChange={handleChange}
                        >
                            <option value="monthly">Monthly</option>
                            <option value="weekly">Weekly</option>
                            <option value="quarterly">Quarterly</option>
                        </select>
                    </div>
                </div>

                <div className="form-row">
                    <div className="form-group">
                        <label className="form-label">Start Date</label>
                        <input
                            type="date"
                            name="start_date"
                            className="form-input"
                            value={formData.start_date}
                            onChange={handleChange}
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">End Date</label>
                        <input
                            type="date"
                            name="end_date"
                            className="form-input"
                            value={formData.end_date}
                            onChange={handleChange}
                            required
                        />
                    </div>
                </div>

                <div className="form-group">
                    <label className="form-label">Tax Slab (%)</label>
                    <select
                        name="tax_slab"
                        className="form-select"
                        value={formData.tax_slab}
                        onChange={handleChange}
                    >
                        <option value="0">0% (No Tax)</option>
                        <option value="5">5%</option>
                        <option value="10">10%</option>
                        <option value="15">15%</option>
                        <option value="20">20%</option>
                        <option value="30">30%</option>
                    </select>
                </div>

                <button
                    type="submit"
                    className="btn btn-primary btn-full"
                    disabled={loading || !formData.fund_id}
                >
                    {loading ? (
                        <>
                            <span className="spinner" style={{ width: 20, height: 20, borderWidth: 2 }}></span>
                            Calculating...
                        </>
                    ) : (
                        '📊 Calculate Returns'
                    )}
                </button>
            </form>
        </div>
    )
}

export default InputForm

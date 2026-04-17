import { useEffect, useMemo, useState } from 'react'
import { BarChart, Bar, CartesianGrid, Legend, LineChart, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from './api'

const cardClass = 'card'

export default function App() {
  const [health, setHealth] = useState(null)
  const [summary, setSummary] = useState(null)
  const [catalog, setCatalog] = useState([])
  const [selectedKey, setSelectedKey] = useState('')
  const [forecastHorizon, setForecastHorizon] = useState(7)
  const [forecastResult, setForecastResult] = useState(null)
  const [replenishmentResult, setReplenishmentResult] = useState(null)
  const [history, setHistory] = useState([])
  const [onHand, setOnHand] = useState(120)
  const [leadTime, setLeadTime] = useState(7)
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const selected = useMemo(() => catalog.find((item) => `${item.store_id}|${item.item_id}` === selectedKey), [catalog, selectedKey])

  async function loadDashboard() {
    try {
      setError('')
      const [healthRes, summaryRes, catalogRes] = await Promise.all([api.health(), api.summary(), api.catalog()])
      setHealth(healthRes)
      setSummary(summaryRes)
      setCatalog(catalogRes.records)
      if (!selectedKey && catalogRes.records.length > 0) {
        const first = catalogRes.records[0]
        setSelectedKey(`${first.store_id}|${first.item_id}`)
        setLeadTime(first.lead_time_days)
      }
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  useEffect(() => {
    async function loadHistory() {
      if (!selected) return
      try {
        const res = await api.history(selected.store_id, selected.item_id)
        setHistory(res.records)
        setLeadTime(selected.lead_time_days)
      } catch (err) {
        setError(err.message)
      }
    }
    loadHistory()
  }, [selected])

  async function handleGenerateData() {
    try {
      setLoading(true)
      setError('')
      const res = await api.generateData({ stores: 4, items: 8, days: 365 })
      setMessage(`${res.message} Rows: ${res.rows}`)
      await loadDashboard()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleTrain() {
    try {
      setLoading(true)
      setError('')
      const res = await api.train()
      setMessage(`Model trained. MAE: ${res.mae.toFixed(2)}, RMSE: ${res.rmse.toFixed(2)}`)
      await loadDashboard()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleForecast() {
    if (!selected) return
    try {
      setLoading(true)
      setError('')
      const res = await api.forecast({
        store_id: selected.store_id,
        item_id: selected.item_id,
        horizon_days: Number(forecastHorizon),
      })
      setForecastResult(res)
      setMessage(`Forecast generated for ${selected.store_id} / ${selected.item_id}`)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleReplenishment() {
    if (!selected) return
    try {
      setLoading(true)
      setError('')
      const res = await api.replenishment({
        store_id: selected.store_id,
        item_id: selected.item_id,
        on_hand: Number(onHand),
        lead_time_days: Number(leadTime),
        service_level: 0.95,
        ordering_cost: 300,
        unit_cost: 100,
        holding_rate: 0.2,
      })
      setReplenishmentResult(res)
      setMessage(`Replenishment analysis ready for ${selected.store_id} / ${selected.item_id}`)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const mergedTrend = useMemo(() => {
    const hist = history.slice(-30).map((row) => ({ date: row.date, historical: row.qty_sold }))
    const forecast = (forecastResult?.forecast || []).map((row) => ({ date: row.date, forecast: row.predicted_qty }))
    const map = new Map()
    for (const row of hist) map.set(row.date, { ...map.get(row.date), ...row })
    for (const row of forecast) map.set(row.date, { ...map.get(row.date), ...row })
    return Array.from(map.values())
  }, [history, forecastResult])

  return (
    <div className="app-shell">
      <header className="hero">
        <div>
          <p className="eyebrow">Industry-Style Student Project</p>
          <h1>Retail Sales Forecasting & Inventory Optimization</h1>
          <p className="subtext">
            Generate a realistic dataset, train a forecasting model, predict demand, and convert the result into reorder recommendations.
          </p>
        </div>
        <div className="hero-actions">
          <button onClick={handleGenerateData} disabled={loading}>Generate Dataset</button>
          <button onClick={handleTrain} disabled={loading} className="secondary">Train Model</button>
        </div>
      </header>

      {error && <div className="banner error">{error}</div>}
      {message && <div className="banner success">{message}</div>}

      <section className="stats-grid">
        <StatCard title="Rows" value={health?.rows ?? '-'} />
        <StatCard title="Stores" value={health?.stores ?? '-'} />
        <StatCard title="Items" value={health?.items ?? '-'} />
        <StatCard title="Total Sales" value={summary ? summary.total_sales.toLocaleString() : '-'} />
        <StatCard title="Avg Daily Sales" value={summary ? summary.avg_daily_sales.toFixed(2) : '-'} />
        <StatCard title="Stockout Days" value={summary?.stockout_days ?? '-'} />
      </section>

      <section className="grid two-col">
        <div className={cardClass}>
          <h2>Category Sales</h2>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={summary?.by_category || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="category" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="qty_sold" name="Units Sold" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className={cardClass}>
          <h2>Recent Sales Trend</h2>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={summary?.trend || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" hide />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="qty_sold" name="Total Units" dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="grid two-col">
        <div className={cardClass}>
          <h2>Forecast Workspace</h2>
          <div className="form-grid">
            <label>
              Store × Item
              <select value={selectedKey} onChange={(e) => setSelectedKey(e.target.value)}>
                <option value="">Select series</option>
                {catalog.map((row) => (
                  <option key={`${row.store_id}|${row.item_id}`} value={`${row.store_id}|${row.item_id}`}>
                    {row.store_id} | {row.item_id} | {row.category} | {row.city}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Forecast Horizon (days)
              <input type="number" value={forecastHorizon} min="1" max="30" onChange={(e) => setForecastHorizon(e.target.value)} />
            </label>
            <label>
              On-Hand Stock
              <input type="number" value={onHand} min="0" onChange={(e) => setOnHand(e.target.value)} />
            </label>
            <label>
              Lead Time (days)
              <input type="number" value={leadTime} min="1" max="60" onChange={(e) => setLeadTime(e.target.value)} />
            </label>
          </div>
          <div className="button-row">
            <button onClick={handleForecast} disabled={loading || !selected}>Generate Forecast</button>
            <button onClick={handleReplenishment} disabled={loading || !selected} className="secondary">Run Replenishment</button>
          </div>
          {selected && (
            <div className="selected-meta">
              <span>Category: {selected.category}</span>
              <span>City: {selected.city}</span>
              <span>Avg Daily Sales: {selected.avg_daily_sales.toFixed(2)}</span>
            </div>
          )}
        </div>

        <div className={cardClass}>
          <h2>History + Forecast</h2>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height={320}>
              <LineChart data={mergedTrend}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" hide />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="historical" name="Historical Sales" dot={false} />
                <Line type="monotone" dataKey="forecast" name="Forecast" dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="grid two-col">
        <div className={cardClass}>
          <h2>Forecast Table</h2>
          <DataTable
            columns={['date', 'predicted_qty']}
            rows={forecastResult?.forecast || []}
          />
        </div>

        <div className={cardClass}>
          <h2>Replenishment Recommendation</h2>
          {replenishmentResult ? (
            <div className="policy-grid">
              <PolicyMetric label="Lead Time Demand" value={replenishmentResult.policy.lead_time_demand} />
              <PolicyMetric label="Safety Stock" value={replenishmentResult.policy.safety_stock} />
              <PolicyMetric label="Reorder Point" value={replenishmentResult.policy.reorder_point} />
              <PolicyMetric label="EOQ" value={replenishmentResult.policy.eoq} />
              <PolicyMetric label="Recommended Order Qty" value={replenishmentResult.policy.recommended_order_qty} />
              <PolicyMetric label="Status" value={replenishmentResult.policy.status} />
            </div>
          ) : (
            <p className="muted">Run replenishment to see inventory policy outputs.</p>
          )}
        </div>
      </section>
    </div>
  )
}

function StatCard({ title, value }) {
  return (
    <div className="stat-card">
      <p>{title}</p>
      <h3>{value}</h3>
    </div>
  )
}

function PolicyMetric({ label, value }) {
  return (
    <div className="policy-metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

function DataTable({ columns, rows }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            {columns.map((col) => <th key={col}>{col}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.length ? rows.map((row, idx) => (
            <tr key={idx}>
              {columns.map((col) => <td key={col}>{row[col]}</td>)}
            </tr>
          )) : (
            <tr>
              <td colSpan={columns.length} className="muted">No data yet</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  )
}

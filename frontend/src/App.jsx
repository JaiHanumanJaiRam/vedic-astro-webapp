import { useState } from 'react'
import BirthForm from './components/BirthForm.jsx'
import BirthChartTab from './components/tabs/BirthChartTab.jsx'
import PlanetsTab from './components/tabs/PlanetsTab.jsx'
import DasaTab from './components/tabs/DasaTab.jsx'
import YogasTab from './components/tabs/YogasTab.jsx'
import HousesTab from './components/tabs/HousesTab.jsx'
import PredictionsTab from './components/tabs/PredictionsTab.jsx'

const TABS = [
  { id: 'chart',       label: 'Birth Chart' },
  { id: 'planets',     label: 'Planets' },
  { id: 'dasa',        label: 'Dasas' },
  { id: 'yogas',       label: 'Yogas' },
  { id: 'houses',      label: 'Houses' },
  { id: 'predictions', label: 'Predictions' },
]

const API_BASE = import.meta.env.VITE_API_URL || ''

export default function App() {
  const [result, setResult]   = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState(null)
  const [activeTab, setActiveTab] = useState('chart')

  async function handleSubmit(formData) {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(`${API_BASE}/api/calculate`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(formData),
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.detail || `Server error ${res.status}`)
      }
      const data = await res.json()
      setResult(data)
      setActiveTab('chart')
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white text-sm font-bold">
              ☿
            </div>
            <div>
              <h1 className="text-base font-semibold text-gray-900 leading-tight">Jyotish Chart</h1>
              <p className="text-xs text-gray-500 leading-tight">Vedic Astrology · Classical Analysis</p>
            </div>
          </div>
          {result && (
            <button
              onClick={() => { setResult(null); setError(null) }}
              className="text-xs text-gray-500 hover:text-gray-700 transition-colors"
            >
              ← New Chart
            </button>
          )}
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-8">
        {!result ? (
          <div className="max-w-lg mx-auto">
            <div className="text-center mb-8">
              <h2 className="text-2xl font-semibold text-gray-900 mb-2">Generate Your Birth Chart</h2>
              <p className="text-gray-500 text-sm">Enter your birth details for a classical Vedic analysis</p>
            </div>
            <BirthForm onSubmit={handleSubmit} loading={loading} error={error} />
          </div>
        ) : (
          <div>
            {/* Chart owner */}
            <div className="mb-6">
              <h2 className="text-xl font-semibold text-gray-900">
                {result.name || 'Chart'} — {result.asc_sign} Lagna
              </h2>
              <p className="text-sm text-gray-500">
                {result.birth_date} · {result.birth_time} · {result.address}
              </p>
            </div>

            {/* Tab bar */}
            <div className="flex flex-wrap gap-1 mb-6 bg-gray-100 p-1 rounded-xl w-fit">
              {TABS.map(t => (
                <button
                  key={t.id}
                  onClick={() => setActiveTab(t.id)}
                  className={`tab-btn ${activeTab === t.id ? 'tab-btn-active' : 'tab-btn-inactive'}`}
                >
                  {t.label}
                </button>
              ))}
            </div>

            {/* Tab content */}
            {activeTab === 'chart'       && <BirthChartTab data={result} />}
            {activeTab === 'planets'     && <PlanetsTab data={result} />}
            {activeTab === 'dasa'        && <DasaTab data={result} />}
            {activeTab === 'yogas'       && <YogasTab data={result} />}
            {activeTab === 'houses'      && <HousesTab data={result} />}
            {activeTab === 'predictions' && <PredictionsTab data={result} />}
          </div>
        )}
      </main>
    </div>
  )
}

import Plot from 'react-plotly.js'
import Card, { CardHeader } from '../ui/Card.jsx'
import Badge from '../ui/Badge.jsx'

function PlanetRow({ planet, info, symbols, colors }) {
  const sym  = symbols?.[planet] || planet[0]
  const sign = info?.sign || '—'
  const deg  = info?.degree != null ? `${info.degree.toFixed(1)}°` : ''
  const house = info?.house || ''
  return (
    <tr className="border-b border-gray-50 last:border-0">
      <td className="py-2 pr-3">
        <span className="font-medium text-gray-800 text-sm">{sym} {planet}</span>
      </td>
      <td className="py-2 pr-3 text-sm text-gray-700">{sign}</td>
      <td className="py-2 pr-3 text-xs text-gray-500">{deg}</td>
      <td className="py-2 text-xs text-gray-500">H{house}</td>
    </tr>
  )
}

export default function BirthChartTab({ data }) {
  const { chart, chart_figure, asc_sign, asc_deg_fmt, ayanamsa, tz_str, planet_symbols, planet_colors, life_summary } = data

  const PLANETS = ['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu']

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
      {/* South Indian chart */}
      <Card className="lg:col-span-1">
        <CardHeader title="South Indian Chart" subtitle={`${asc_sign} Lagna · Lahiri Ayanamsa ${ayanamsa?.toFixed(2)}°`} />
        {chart_figure ? (
          <Plot
            data={chart_figure.data}
            layout={{
              ...chart_figure.layout,
              paper_bgcolor: 'transparent',
              plot_bgcolor:  'transparent',
              margin: { l: 10, r: 10, t: 10, b: 10 },
              autosize: true,
            }}
            config={{ displayModeBar: false, responsive: true }}
            style={{ width: '100%', height: 380 }}
          />
        ) : (
          <div className="h-64 flex items-center justify-center text-gray-400 text-sm">No chart data</div>
        )}
      </Card>

      {/* Planet positions */}
      <div className="flex flex-col gap-5">
        <Card>
          <CardHeader title="Planet Positions" />
          <table className="w-full">
            <thead>
              <tr className="text-xs text-gray-400 uppercase tracking-wide">
                <th className="text-left pb-2">Planet</th>
                <th className="text-left pb-2">Sign</th>
                <th className="text-left pb-2">Degree</th>
                <th className="text-left pb-2">House</th>
              </tr>
            </thead>
            <tbody>
              {PLANETS.map(p => (
                chart?.[p] && <PlanetRow key={p} planet={p} info={chart[p]} symbols={planet_symbols} colors={planet_colors} />
              ))}
            </tbody>
          </table>
        </Card>

        <Card>
          <CardHeader title="Chart Details" />
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-gray-50 rounded-lg px-3 py-2.5">
              <p className="text-xs text-gray-500 mb-0.5">Ascendant</p>
              <p className="text-sm font-semibold text-gray-900">{asc_sign} {asc_deg_fmt}</p>
            </div>
            <div className="bg-gray-50 rounded-lg px-3 py-2.5">
              <p className="text-xs text-gray-500 mb-0.5">Timezone</p>
              <p className="text-sm font-semibold text-gray-900">{tz_str}</p>
            </div>
            <div className="bg-gray-50 rounded-lg px-3 py-2.5">
              <p className="text-xs text-gray-500 mb-0.5">Ayanamsa</p>
              <p className="text-sm font-semibold text-gray-900">Lahiri {ayanamsa?.toFixed(3)}°</p>
            </div>
            <div className="bg-gray-50 rounded-lg px-3 py-2.5">
              <p className="text-xs text-gray-500 mb-0.5">System</p>
              <p className="text-sm font-semibold text-gray-900">Whole Sign</p>
            </div>
          </div>
        </Card>
      </div>

      {/* Life summary */}
      {life_summary && (
        <Card className="lg:col-span-2">
          <CardHeader title="Life Summary" />
          <p className="text-sm text-gray-700 leading-relaxed">{life_summary}</p>
        </Card>
      )}
    </div>
  )
}

import Card, { CardHeader } from '../ui/Card.jsx'
import Badge from '../ui/Badge.jsx'

const QUALITY_COLOR = {
  'Excellent': 'green',
  'Good':      'blue',
  'Mixed':     'amber',
  'Weak':      'red',
  'Average':   'gray',
}

export default function HousesTab({ data }) {
  const { house_analysis, house_significations, chart } = data

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
      {Array.from({ length: 12 }, (_, i) => i + 1).map(houseNum => {
        const analysis = house_analysis?.[houseNum] || house_analysis?.[String(houseNum)]
        const sigs     = house_significations?.[houseNum] || house_significations?.[String(houseNum)]
        const quality  = analysis?.quality || ''

        // Planets in this house
        const planetsInHouse = Object.entries(chart || {})
          .filter(([, info]) => info?.house === houseNum)
          .map(([name]) => name)

        return (
          <Card key={houseNum}>
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <div className="w-7 h-7 rounded-full bg-indigo-100 text-indigo-700 text-xs font-bold flex items-center justify-center">
                  {houseNum}
                </div>
                <span className="text-sm font-semibold text-gray-900">
                  {analysis?.sign || `House ${houseNum}`}
                </span>
              </div>
              {quality && <Badge color={QUALITY_COLOR[quality] || 'gray'}>{quality}</Badge>}
            </div>

            {planetsInHouse.length > 0 && (
              <div className="flex flex-wrap gap-1 mb-3">
                {planetsInHouse.map(p => (
                  <span key={p} className="badge bg-gray-100 text-gray-600">{p}</span>
                ))}
              </div>
            )}

            {analysis?.lord && (
              <p className="text-xs text-gray-500 mb-2">
                Lord: <span className="font-medium text-gray-700">{analysis.lord}</span>
                {analysis.lord_house && ` in H${analysis.lord_house}`}
              </p>
            )}

            {analysis?.description && (
              <p className="text-xs text-gray-600 leading-relaxed">{analysis.description}</p>
            )}

            {sigs && !analysis?.description && (
              <p className="text-xs text-gray-500 leading-relaxed">
                {Array.isArray(sigs) ? sigs.join(', ') : sigs}
              </p>
            )}
          </Card>
        )
      })}
    </div>
  )
}

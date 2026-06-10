import Card, { CardHeader } from '../ui/Card.jsx'
import Badge from '../ui/Badge.jsx'

const STRENGTH_COLOR = {
  'Strong':   'green',
  'Moderate': 'amber',
  'Weak':     'gray',
  'Present':  'indigo',
}

export default function YogasTab({ data }) {
  const { yogas } = data

  if (!yogas || yogas.length === 0) {
    return (
      <Card>
        <p className="text-sm text-gray-500 text-center py-8">No classical yogas detected in this chart.</p>
      </Card>
    )
  }

  const positive = yogas.filter(y => !y.negative)
  const negative = yogas.filter(y => y.negative)

  return (
    <div className="space-y-5">
      {positive.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">
            Auspicious Yogas ({positive.length})
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {positive.map((yoga, i) => (
              <Card key={i}>
                <div className="flex items-start justify-between mb-2">
                  <h4 className="text-sm font-semibold text-gray-900">{yoga.name}</h4>
                  {yoga.strength && (
                    <Badge color={STRENGTH_COLOR[yoga.strength] || 'gray'}>{yoga.strength}</Badge>
                  )}
                </div>
                <p className="text-sm text-gray-600 leading-relaxed">{yoga.description}</p>
                {yoga.planets && (
                  <p className="text-xs text-gray-400 mt-2">Planets: {yoga.planets.join(', ')}</p>
                )}
              </Card>
            ))}
          </div>
        </div>
      )}

      {negative.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">
            Challenging Yogas ({negative.length})
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {negative.map((yoga, i) => (
              <Card key={i} className="border-amber-100">
                <div className="flex items-start justify-between mb-2">
                  <h4 className="text-sm font-semibold text-gray-900">{yoga.name}</h4>
                  <Badge color="amber">Note</Badge>
                </div>
                <p className="text-sm text-gray-600 leading-relaxed">{yoga.description}</p>
                {yoga.planets && (
                  <p className="text-xs text-gray-400 mt-2">Planets: {yoga.planets.join(', ')}</p>
                )}
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

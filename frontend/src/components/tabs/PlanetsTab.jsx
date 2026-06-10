import Card, { CardHeader } from '../ui/Card.jsx'
import Badge from '../ui/Badge.jsx'

const DIGNITY_COLOR = {
  'Exalted':         'green',
  'Own Sign':        'indigo',
  'Mulatrikona':     'blue',
  'Friendly Sign':   'blue',
  'Neutral Sign':    'gray',
  'Enemy Sign':      'amber',
  'Debilitated':     'red',
}

const PLANETS = ['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu']

export default function PlanetsTab({ data }) {
  const { chart, planet_symbols, planet_significations } = data

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
      {PLANETS.map(planet => {
        const info = chart?.[planet]
        if (!info) return null
        const sym  = planet_symbols?.[planet] || planet[0]
        const dignity = info.dignity || ''
        const dColor  = DIGNITY_COLOR[dignity] || 'gray'

        return (
          <Card key={planet}>
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <span className="text-lg">{sym}</span>
                <span className="font-semibold text-gray-900">{planet}</span>
              </div>
              {dignity && <Badge color={dColor}>{dignity}</Badge>}
            </div>

            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Sign</span>
                <span className="font-medium text-gray-800">{info.sign}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">House</span>
                <span className="font-medium text-gray-800">H{info.house}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Degree</span>
                <span className="font-medium text-gray-800">{info.degree?.toFixed(2)}°</span>
              </div>
              {info.nakshatra && (
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">Nakshatra</span>
                  <span className="font-medium text-gray-800">{info.nakshatra}</span>
                </div>
              )}
              {info.retrograde && (
                <div className="mt-2">
                  <Badge color="purple">Retrograde ℞</Badge>
                </div>
              )}
            </div>

            {planet_significations?.[planet] && (
              <div className="mt-3 pt-3 border-t border-gray-100">
                <p className="text-xs text-gray-500 leading-relaxed">
                  {Array.isArray(planet_significations[planet])
                    ? planet_significations[planet].join(' · ')
                    : planet_significations[planet]}
                </p>
              </div>
            )}
          </Card>
        )
      })}
    </div>
  )
}

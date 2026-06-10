import { useState } from 'react'
import Card, { CardHeader } from '../ui/Card.jsx'
import Badge from '../ui/Badge.jsx'

const QUALITY_COLOR = {
  'Excellent':   'green',
  'Favourable':  'green',
  'Good':        'blue',
  'Promising':   'blue',
  'Mixed':       'amber',
  'Challenging': 'orange',
  'Difficult':   'red',
}

const SAHAM_ICON = {
  'Favourable':  '🟢',
  'Promising':   '🔵',
  'Mixed':       '🟡',
  'Challenging': '🟠',
  'Difficult':   '🔴',
}

const TRANSIT_COLOR = {
  'Auspicious':     'bg-green-50 border-green-200',
  'Cautionary':     'bg-amber-50 border-amber-200',
  'Transformative': 'bg-purple-50 border-purple-200',
}

const TRANSIT_BADGE = {
  'Auspicious':     'green',
  'Cautionary':     'amber',
  'Transformative': 'purple',
}

export default function PredictionsTab({ data }) {
  const { dasa_pred, current_maha, current_antar, planet_symbols, sahams, saham_what_is, transit_data, dasas } = data
  const [openSaham, setOpenSaham] = useState(null)

  const maha  = current_maha?.planet
  const antar = current_antar?.planet

  // Upcoming antardasas for current mahadasa
  const currentMahaDasa  = dasas?.find(d => d.planet === maha && !d.is_past)
  const upcomingAntardasa = currentMahaDasa?.antardasas?.filter(a => {
    const end = new Date(a.end)
    return end > new Date()
  }).slice(0, 6) || []

  return (
    <div className="space-y-5">
      {/* Current period header */}
      {maha && (
        <Card className="bg-gradient-to-br from-indigo-50 to-white border-indigo-200">
          <div className="flex items-center gap-3 mb-1">
            <span className="text-2xl">{planet_symbols?.[maha]}</span>
            <div>
              <h2 className="text-lg font-semibold text-gray-900">{maha} Mahadasa</h2>
              {antar && (
                <p className="text-sm text-gray-500">
                  {planet_symbols?.[antar]} {antar} Antardasa · ends {current_antar?.end?.split('T')[0]}
                </p>
              )}
            </div>
          </div>
          {dasa_pred?.maha_role && (
            <div className="flex gap-2 mt-2">
              <Badge color="indigo">{maha}: {dasa_pred.maha_role.quality}</Badge>
              {antar && dasa_pred?.antar_role && (
                <Badge color="gray">{antar}: {dasa_pred.antar_role.quality}</Badge>
              )}
            </div>
          )}
        </Card>
      )}

      {/* House-specific dasa result */}
      {dasa_pred?.house_result && (
        <Card>
          <CardHeader
            title={`What ${maha} Mahadasa Means For You — H${dasa_pred.house_result[0]}`}
            subtitle={`${maha} sits in House ${dasa_pred.house_result[0]} (${dasa_pred.house_result[1]})`}
          />
          <p className="text-sm text-gray-700 leading-relaxed">{dasa_pred.house_result[2]}</p>
        </Card>
      )}

      {/* Antardasa quality */}
      {dasa_pred?.antar_quality && (
        <Card>
          <CardHeader
            title={`${maha}–${antar} Antardasa Quality`}
            right={
              <Badge color={QUALITY_COLOR[dasa_pred.antar_quality.quality] || 'gray'}>
                {dasa_pred.antar_quality.quality}
              </Badge>
            }
          />
          <div className="flex gap-2 mb-3">
            {dasa_pred.antar_quality.relationship && (
              <Badge color={dasa_pred.antar_quality.relationship === 'Friend' ? 'green' : dasa_pred.antar_quality.relationship === 'Enemy' ? 'red' : 'gray'}>
                {maha} → {antar}: {dasa_pred.antar_quality.relationship}
              </Badge>
            )}
          </div>
          <p className="text-sm text-gray-700 leading-relaxed">{dasa_pred.antar_quality.description}</p>
        </Card>
      )}

      {/* Life areas activated */}
      {dasa_pred?.activated_events?.length > 0 && (
        <Card>
          <CardHeader title="Life Areas Activated This Period" />
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
            {dasa_pred.activated_events.map((ev, i) => (
              <div key={i} className="bg-gray-50 rounded-lg px-3 py-2.5 flex items-start gap-2">
                <span className="text-lg">{ev.icon}</span>
                <div>
                  <p className="text-xs font-medium text-gray-800">{ev.title}</p>
                  <p className="text-xs text-gray-500 mt-0.5">{ev.note}</p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* General themes */}
      {dasa_pred && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {dasa_pred.general_theme && (
            <Card>
              <CardHeader title="General Theme" />
              <p className="text-sm text-gray-700 leading-relaxed">{dasa_pred.general_theme}</p>
            </Card>
          )}
          {dasa_pred.favourable && (
            <Card>
              <CardHeader title="Favourable Areas" />
              <p className="text-sm text-gray-700 leading-relaxed">{dasa_pred.favourable}</p>
            </Card>
          )}
          {dasa_pred.challenges && (
            <Card>
              <CardHeader title="Watch Points" />
              <p className="text-sm text-gray-700 leading-relaxed">{dasa_pred.challenges}</p>
            </Card>
          )}
          {dasa_pred.house_lordship_context && (
            <Card>
              <CardHeader title="House Lordship" />
              <p className="text-sm text-gray-700 leading-relaxed">{dasa_pred.house_lordship_context}</p>
            </Card>
          )}
        </div>
      )}

      {/* Upcoming antardasas */}
      {upcomingAntardasa.length > 0 && (
        <Card>
          <CardHeader title="Upcoming Antardasas" subtitle={`Within ${maha} Mahadasa`} />
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-xs text-gray-400 uppercase tracking-wide border-b border-gray-100">
                  <th className="text-left pb-2">Antardasa</th>
                  <th className="text-left pb-2">Start</th>
                  <th className="text-left pb-2">End</th>
                  <th className="text-left pb-2">Duration</th>
                </tr>
              </thead>
              <tbody>
                {upcomingAntardasa.map((a, i) => {
                  const isNow = a.planet === antar
                  return (
                    <tr key={i} className={`border-b border-gray-50 last:border-0 ${isNow ? 'bg-amber-50' : ''}`}>
                      <td className="py-2 pr-3 font-medium text-gray-800">
                        {planet_symbols?.[a.planet]} {a.planet} {isNow && <Badge color="amber" className="ml-1">Now</Badge>}
                      </td>
                      <td className="py-2 pr-3 text-gray-600">{a.start?.split('T')[0]}</td>
                      <td className="py-2 pr-3 text-gray-600">{a.end?.split('T')[0]}</td>
                      <td className="py-2 text-gray-500">{a.duration_str}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* Transit analysis */}
      {transit_data?.analysis?.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">
            Gochara · Current Transits
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {transit_data.analysis.map((t, i) => (
              <div key={i} className={`card border ${TRANSIT_COLOR[t.type] || 'bg-gray-50 border-gray-200'}`}>
                <div className="flex items-center justify-between mb-2">
                  <h4 className="text-sm font-semibold text-gray-900">{t.title}</h4>
                  <Badge color={TRANSIT_BADGE[t.type] || 'gray'}>{t.type}</Badge>
                </div>
                <p className="text-sm text-gray-700 leading-relaxed">{t.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Sahams */}
      {sahams && Object.keys(sahams).length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">
            Sahams · Arabic Parts
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
            {Object.entries(sahams).map(([name, s]) => {
              const icon = SAHAM_ICON[s.assessment] || '⚪'
              const isOpen = openSaham === name
              return (
                <button
                  key={name}
                  onClick={() => setOpenSaham(isOpen ? null : name)}
                  className="card text-left hover:bg-gray-50 transition-colors w-full"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span>{icon}</span>
                      <span className="text-sm font-medium text-gray-800">{name}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-gray-500">{s.sign} H{s.house}</span>
                      <Badge color={QUALITY_COLOR[s.assessment] || 'gray'}>{s.assessment}</Badge>
                    </div>
                  </div>
                  {isOpen && (
                    <div className="mt-3 pt-3 border-t border-gray-100">
                      <p className="text-xs text-gray-500 mb-1">
                        {saham_what_is?.[name] || ''}
                      </p>
                      {s.factors?.length > 0 && (
                        <ul className="text-xs text-gray-600 space-y-0.5">
                          {s.factors.map((f, i) => <li key={i}>• {f}</li>)}
                        </ul>
                      )}
                    </div>
                  )}
                </button>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}

import { useState } from 'react'
import Card, { CardHeader } from '../ui/Card.jsx'
import Badge from '../ui/Badge.jsx'

function dasaBadgeColor(planet) {
  const MAP = {
    Sun: 'amber', Moon: 'blue', Mars: 'red', Rahu: 'purple',
    Jupiter: 'indigo', Saturn: 'gray', Mercury: 'green', Ketu: 'orange', Venus: 'indigo',
  }
  return MAP[planet] || 'gray'
}

function progressPercent(dasa, today = new Date()) {
  const start = new Date(dasa.start)
  const end   = new Date(dasa.end)
  const pct   = ((today - start) / (end - start)) * 100
  return Math.max(0, Math.min(100, pct))
}

export default function DasaTab({ data }) {
  const { dasas, current_maha, current_antar, current_pratyantar, planet_symbols } = data
  const [expanded, setExpanded] = useState(current_maha?.planet || null)

  const today = new Date()

  return (
    <div className="space-y-4">
      {/* Current period card */}
      {current_maha && (
        <Card className="border-indigo-200 bg-indigo-50/30">
          <CardHeader title="Current Dasa Period" />
          <div className="flex flex-wrap gap-3">
            <div>
              <p className="text-xs text-gray-500 mb-1">Mahadasa</p>
              <Badge color={dasaBadgeColor(current_maha.planet)} className="text-sm px-3 py-1">
                {planet_symbols?.[current_maha.planet]} {current_maha.planet}
              </Badge>
            </div>
            {current_antar && (
              <div>
                <p className="text-xs text-gray-500 mb-1">Antardasa</p>
                <Badge color={dasaBadgeColor(current_antar.planet)} className="text-sm px-3 py-1">
                  {planet_symbols?.[current_antar.planet]} {current_antar.planet}
                </Badge>
              </div>
            )}
            {current_pratyantar && (
              <div>
                <p className="text-xs text-gray-500 mb-1">Pratyantar</p>
                <Badge color={dasaBadgeColor(current_pratyantar.planet)} className="text-sm px-3 py-1">
                  {planet_symbols?.[current_pratyantar.planet]} {current_pratyantar.planet}
                </Badge>
              </div>
            )}
          </div>
          {current_antar && (
            <p className="mt-2 text-xs text-gray-500">
              Antardasa ends: {current_antar.end?.split('T')[0]} · {current_antar.remaining_str}
            </p>
          )}
        </Card>
      )}

      {/* Mahadasa timeline */}
      <Card>
        <CardHeader title="Vimsottari Mahadasa Sequence" subtitle="120-year cycle" />
        <div className="space-y-2">
          {dasas?.map(dasa => {
            const isCurrent = dasa.planet === current_maha?.planet && !dasa.is_past
            const isPast    = dasa.is_past
            const isExpanded = expanded === dasa.planet + dasa.start

            return (
              <div key={dasa.planet + dasa.start}>
                <button
                  onClick={() => setExpanded(isExpanded ? null : dasa.planet + dasa.start)}
                  className={`w-full text-left rounded-lg px-3 py-2.5 transition-colors ${
                    isCurrent ? 'bg-indigo-50 border border-indigo-200' :
                    isPast    ? 'opacity-50 bg-gray-50' : 'hover:bg-gray-50'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="text-base">{planet_symbols?.[dasa.planet]}</span>
                      <span className={`text-sm font-medium ${isCurrent ? 'text-indigo-700' : 'text-gray-700'}`}>
                        {dasa.planet}
                      </span>
                      {isCurrent && <Badge color="indigo">Active</Badge>}
                    </div>
                    <div className="flex items-center gap-3 text-xs text-gray-500">
                      <span>{dasa.start?.split('T')[0]} – {dasa.end?.split('T')[0]}</span>
                      <span>{dasa.duration_str}</span>
                    </div>
                  </div>
                  {isCurrent && (
                    <div className="mt-2">
                      <div className="h-1.5 bg-indigo-100 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-indigo-500 rounded-full"
                          style={{ width: `${progressPercent(dasa)}%` }}
                        />
                      </div>
                      <p className="text-xs text-gray-500 mt-1">{dasa.remaining_str}</p>
                    </div>
                  )}
                </button>

                {/* Antardasa list */}
                {isExpanded && dasa.antardasas?.length > 0 && (
                  <div className="ml-4 mt-1 space-y-0.5">
                    {dasa.antardasas.map(a => {
                      const isCurAntar = a.planet === current_antar?.planet &&
                                         isCurrent
                      return (
                        <div
                          key={a.planet + a.start}
                          className={`flex items-center justify-between rounded px-3 py-1.5 text-xs ${
                            isCurAntar ? 'bg-amber-50 text-amber-800' : 'text-gray-500 hover:bg-gray-50'
                          }`}
                        >
                          <span>{planet_symbols?.[a.planet]} {a.planet} {isCurAntar && '← now'}</span>
                          <span>{a.start?.split('T')[0]} – {a.end?.split('T')[0]}</span>
                        </div>
                      )
                    })}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </Card>
    </div>
  )
}

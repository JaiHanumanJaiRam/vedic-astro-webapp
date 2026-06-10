const COLOR_MAP = {
  indigo:  'bg-indigo-100 text-indigo-700',
  green:   'bg-green-100 text-green-700',
  amber:   'bg-amber-100 text-amber-700',
  red:     'bg-red-100 text-red-700',
  purple:  'bg-purple-100 text-purple-700',
  blue:    'bg-blue-100 text-blue-700',
  gray:    'bg-gray-100 text-gray-600',
  orange:  'bg-orange-100 text-orange-700',
}

export default function Badge({ children, color = 'gray', className = '' }) {
  return (
    <span className={`badge ${COLOR_MAP[color] || COLOR_MAP.gray} ${className}`}>
      {children}
    </span>
  )
}

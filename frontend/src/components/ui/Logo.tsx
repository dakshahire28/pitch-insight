import React from 'react'

interface Props {
  size?: number
  color?: string
}

export function Logo({ size = 28, color = '#ffffff' }: Props) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 100 120"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      style={{ display: 'block', filter: 'drop-shadow(0 0 6px rgba(255, 255, 255, 0.35))' }}
      aria-label="Pitch Insight Logo"
    >
      {/* Top main spike */}
      <path d="M36 4 L46 42 L34 44 Z" fill={color} />
      {/* Upper-left & upper-right secondary spikes */}
      <path d="M18 39 L33 46 L27 52 Z" fill={color} />
      <path d="M68 42 L57 52 L53 45 Z" fill={color} />
      {/* Left spike */}
      <path d="M3 55 L30 51 L31 61 Z" fill={color} />
      {/* Right spike */}
      <path d="M97 65 L61 56 L60 66 Z" fill={color} />
      {/* Central angular ring / crown */}
      <path
        d="M32 42 L53 43 L64 55 L55 71 L49 65 L55 56 L49 52 L45 55 L42 52 L36 55 L41 64 L36 70 L25 56 Z"
        fill={color}
      />
      {/* Inner center diamond */}
      <path d="M44 54 L49 60 L44 66 L39 60 Z" fill={color} />
      {/* Lower small diamond */}
      <path d="M46 69 L52 74 L46 79 L40 74 Z" fill={color} />
      {/* Bottom hollowed spear / spike */}
      <path
        fillRule="evenodd"
        clipRule="evenodd"
        d="M46 77 L54 85 L56 116 L40 85 Z M46 83 L49 87 L46 92 L43 87 Z"
        fill={color}
      />
    </svg>
  )
}

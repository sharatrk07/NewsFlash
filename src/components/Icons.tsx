import type { SVGProps } from 'react'

const base: SVGProps<SVGSVGElement> = { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 2, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true }
const make = (d: string) =>
  function Icon(props: SVGProps<SVGSVGElement>) {
    return <svg {...base} {...props} dangerouslySetInnerHTML={{ __html: d }} />
  }

export const BoltIcon = make('<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>')
export const SearchIcon = make('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>')
export const SunIcon = make('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>')
export const MoonIcon = make('<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>')
export const BookmarkIcon = make('<path d="M6 3h12v18l-6-4-6 4z"/>')
export const ShareIcon = make('<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/>')
export const ExternalIcon = make('<path d="M14 4h6v6M20 4 10 14M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>')
export const CloseIcon = make('<path d="M6 6l12 12M18 6 6 18"/>')
export const ClockIcon = make('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>')
export const SparkIcon = make('<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>')
export const DownloadIcon = make('<path d="M12 3v12M7 10l5 5 5-5M4 21h16"/>')
export const CopyIcon = make('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>')

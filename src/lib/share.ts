import type { Article } from '../types'

export interface ShareTarget {
  id: string
  label: string
  href: (article: Article) => string
}

const text = (a: Article) => `${a.title} (${a.source})`
const enc = encodeURIComponent

export const SHARE_TARGETS: ShareTarget[] = [
  { id: 'whatsapp', label: 'WhatsApp', href: (a) => `https://wa.me/?text=${enc(`${text(a)} ${a.url}`)}` },
  { id: 'x', label: 'X', href: (a) => `https://twitter.com/intent/tweet?text=${enc(text(a))}&url=${enc(a.url)}` },
  { id: 'telegram', label: 'Telegram', href: (a) => `https://t.me/share/url?url=${enc(a.url)}&text=${enc(text(a))}` },
  { id: 'email', label: 'Email', href: (a) => `mailto:?subject=${enc(a.title)}&body=${enc(`${text(a)}\n${a.url}`)}` },
]

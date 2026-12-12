export type Region = 'in' | 'us'
export type Category = 'general' | 'business' | 'entertainment' | 'health' | 'science' | 'sports' | 'technology'

export interface Mood {
  score: number
  emoji: string
  label: string
}

export interface Article {
  id: string
  title: string
  url: string
  source: string
  publishedAt: string
  description: string
  image: string
  category: Category
  readMinutes: number | null
  mood: Mood
}

export interface NewsResponse {
  provider: 'newsapi' | 'rss'
  fallback: boolean
  sources: string[]
  articles: Article[]
}

export interface HomeResponse {
  provider: 'newsapi' | 'rss'
  fallback: boolean
  sources: string[]
  categories: Record<Category, Article[]>
}

export interface SummaryResponse {
  summary: string[]
  basedOn: 'article' | 'preview'
  readMinutes: number | null
  mood: Mood
}

export interface BriefingStory extends Article {
  summary: string[]
  basedOn: 'article' | 'preview'
}

export interface BriefingResponse {
  provider: 'newsapi' | 'rss'
  fallback: boolean
  mood: Mood
  readMinutes: number
  categories: Category[]
  stories: BriefingStory[]
}

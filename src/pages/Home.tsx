import { useMemo } from 'react'
import { Link } from 'react-router-dom'
import { BackupBanner, Empty, ErrorBox, Skeletons } from '../components/States'
import { ClockIcon, ExternalIcon } from '../components/Icons'
import { MoodChip } from '../components/MoodChip'
import { StoryCard, Thumb } from '../components/StoryCard'
import { api, useLoad } from '../lib/api'
import { categoryLabel } from '../lib/categories'
import { timeAgo } from '../lib/format'
import { averageMood, moodColor } from '../lib/mood'
import { moodMinStore, regionStore } from '../lib/prefs'
import type { Article, Category, HomeResponse } from '../types'

function latestAcross(home: HomeResponse, count: number): Article[] {
  const seen = new Set<string>()
  return Object.values(home.categories)
    .flat()
    .filter((a) => !seen.has(a.id) && !!seen.add(a.id))
    .sort((a, b) => b.publishedAt.localeCompare(a.publishedAt))
    .slice(0, count)
}

function MoodOfTheDay({ home }: { home: HomeResponse }) {
  const rows = (Object.entries(home.categories) as [Category, Article[]][])
    .filter(([, list]) => list.length)
    .map(([category, list]) => ({ category, mood: averageMood(list.map((a) => a.mood)) }))
  const overall = averageMood(rows.map((r) => r.mood))
  return (
    <aside className="mod">
      <span className="eyebrow soft">Mood of the day</span>
      <div className="bigmood"><span aria-hidden>{overall.emoji}</span><b>{overall.score}</b><small>/10 · {overall.label}</small></div>
      <p className="sub">Average feeling of today’s headlines, estimated from their wording.</p>
      {rows.map(({ category, mood }) => (
        <Link className="mrow" key={category} to={`/c/${category}`}>
          <span>{categoryLabel(category)}</span>
          <div className="mbar"><div style={{ width: `${mood.score * 10}%`, background: moodColor(mood.score) }} /></div>
          <b>{mood.emoji} {mood.score}</b>
        </Link>
      ))}
    </aside>
  )
}

export default function Home() {
  const region = regionStore.use()
  const min = moodMinStore.use()
  const { data, error, loading, retry } = useLoad((signal) => api.home(region, signal), `home:${region}`)

  const stories = useMemo(() => (data ? latestAcross(data, 40).filter((a) => a.mood.score >= min) : []), [data, min])
  const hero = stories.find((a) => a.image) ?? stories[0]
  const rest = stories.filter((a) => a !== hero)

  if (loading) return <Skeletons />
  if (error || !data) return <ErrorBox message={error ?? 'No stories came back.'} onRetry={retry} />

  return (
    <>
      <BackupBanner show={data.fallback} />
      {!hero ? (
        <Empty title="No stories match this mood">Lower the mood filter to see more headlines.</Empty>
      ) : (
        <div className="top2">
          <article className="hero">
            <Thumb article={hero} className="herobg" />
            <div className="shade" />
            <div className="hc">
              <span className="eyebrow">⚡ Top story{hero.category !== 'general' && ` · ${categoryLabel(hero.category)}`}</span>
              <h1>{hero.title}</h1>
              {hero.description && <p>{hero.description}</p>}
              <div className="meta"><b>{hero.source}</b> · {timeAgo(hero.publishedAt)}{hero.readMinutes && <> · <ClockIcon className="mini" /> {hero.readMinutes} min read</>}</div>
              <div className="actions">
                <MoodChip mood={hero.mood} large />
                <a className="btn primary" href={hero.url} target="_blank" rel="noopener noreferrer">Full story <ExternalIcon /></a>
              </div>
            </div>
          </article>
          <MoodOfTheDay home={data} />
        </div>
      )}
      {rest.length > 0 && (
        <>
          <div className="sec"><h2>Latest</h2><span className="sub2">{rest.length} stories, newest first</span></div>
          <div className="grid">{rest.slice(0, 18).map((a) => <StoryCard key={a.id} article={a} />)}</div>
        </>
      )}
    </>
  )
}

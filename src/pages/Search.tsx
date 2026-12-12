import { useSearchParams } from 'react-router-dom'
import { BackupBanner, Empty, ErrorBox, Skeletons } from '../components/States'
import { StoryCard } from '../components/StoryCard'
import { api, useLoad } from '../lib/api'
import { moodMinStore, regionStore } from '../lib/prefs'

export default function Search() {
  const [params] = useSearchParams()
  const q = (params.get('q') ?? '').trim().slice(0, 80)
  const region = regionStore.use()
  const min = moodMinStore.use()
  const { data, error, loading, retry } = useLoad((signal) => (q ? api.news(region, 'general', q, signal) : Promise.resolve(null)), `search:${region}:${q}`)

  if (!q) return <Empty title="Search the news">Type a topic in the search box, for example “cricket” or “budget”.</Empty>
  const shown = data?.articles.filter((a) => a.mood.score >= min) ?? []
  return (
    <>
      <div className="page-h"><h1>Results for “{q}”</h1>{data && <p>{shown.length} stories</p>}</div>
      {loading && <Skeletons />}
      {error && <ErrorBox message={error} onRetry={retry} />}
      {data && <BackupBanner show={data.fallback} />}
      {data && (shown.length ? <div className="grid">{shown.map((a) => <StoryCard key={a.id} article={a} />)}</div> : <Empty title="Nothing found">Try a shorter or different word.</Empty>)}
    </>
  )
}

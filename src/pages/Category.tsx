import { Navigate, useParams } from 'react-router-dom'
import { BackupBanner, Empty, ErrorBox, Skeletons } from '../components/States'
import { StoryCard } from '../components/StoryCard'
import { api, useLoad } from '../lib/api'
import { categoryLabel, isCategory } from '../lib/categories'
import { moodMinStore, regionStore } from '../lib/prefs'

export default function CategoryPage() {
  const { id } = useParams()
  if (!isCategory(id)) return <Navigate to="/" replace />
  return <CategoryList id={id} />
}

function CategoryList({ id }: { id: Parameters<typeof api.news>[1] }) {
  const region = regionStore.use()
  const min = moodMinStore.use()
  const { data, error, loading, retry } = useLoad((signal) => api.news(region, id, '', signal), `cat:${region}:${id}`)

  return (
    <>
      <div className="page-h"><h1>{categoryLabel(id)}</h1><p>Latest {categoryLabel(id).toLowerCase()} stories{data?.sources.length ? ` from ${data.sources.join(', ')}` : ''}.</p></div>
      {loading && <Skeletons />}
      {error && <ErrorBox message={error} onRetry={retry} />}
      {data && (
        <>
          <BackupBanner show={data.fallback} />
          {(() => {
            const shown = data.articles.filter((a) => a.mood.score >= min)
            return shown.length ? <div className="grid">{shown.map((a) => <StoryCard key={a.id} article={a} />)}</div> : <Empty title="No stories match this mood">Lower the mood filter to see more.</Empty>
          })()}
        </>
      )}
    </>
  )
}

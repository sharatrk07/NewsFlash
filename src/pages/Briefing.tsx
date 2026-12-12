import { BackupBanner, ErrorBox } from '../components/States'
import { ExternalIcon } from '../components/Icons'
import { MoodChip } from '../components/MoodChip'
import { SaveButton } from '../components/SaveButton'
import { ShareMenu } from '../components/ShareMenu'
import { Thumb } from '../components/StoryCard'
import { api, useLoad } from '../lib/api'
import { categoryLabel } from '../lib/categories'
import { regionStore } from '../lib/prefs'

export default function Briefing() {
  const region = regionStore.use()
  const { data, error, loading, retry } = useLoad((signal) => api.briefing(region, signal), `briefing:${region}`)

  return (
    <>
      <div className="page-h">
        <h1>⚡ Your 5-minute briefing</h1>
        <p>Five stories from five topics, each in two sentences, so you can catch up in five minutes or less.</p>
      </div>
      {loading && (
        <div className="notice" aria-busy="true">
          <b>Putting your briefing together…</b>
          <p>We are reading today’s top stories. This can take up to ten seconds.</p>
        </div>
      )}
      {error && <ErrorBox message={error} onRetry={retry} />}
      {data && (
        <>
          <BackupBanner show={data.fallback} />
          <div className="brief-top">
            <MoodChip mood={data.mood} large />
            <span className="sub">Overall mood of this briefing · about {data.readMinutes} min to read</span>
          </div>
          <ol className="briefs">
            {data.stories.map((story, index) => (
              <li className="brief-item" key={story.id}>
                <span className="num" aria-hidden>{index + 1}</span>
                <Thumb article={story} className="bt" />
                <div className="si">
                  <div className="meta"><b>{categoryLabel(story.category)}</b> · {story.source} <MoodChip mood={story.mood} /></div>
                  <h3>{story.title}</h3>
                  {story.summary.map((line) => <p key={line} className="bline">{line}</p>)}
                  {story.basedOn === 'preview' && <p className="sub">Short preview from the publisher.</p>}
                  <div className="actions">
                    <a className="btn sm primary" href={story.url} target="_blank" rel="noopener noreferrer">Read on {story.source} <ExternalIcon /></a>
                    <ShareMenu article={story} />
                    <SaveButton article={story} />
                  </div>
                </div>
              </li>
            ))}
          </ol>
          <p className="sub done">That’s your briefing. You’re caught up. ✅</p>
        </>
      )}
    </>
  )
}

export function Skeletons({ count = 6 }: { count?: number }) {
  return (
    <div className="grid" aria-busy="true" aria-label="Loading stories">
      {Array.from({ length: count }, (_, i) => (
        <div className="card skel" key={i}>
          <div className="thumb" />
          <div className="cbody"><i /><i /><i className="short" /></div>
        </div>
      ))}
    </div>
  )
}

export function ErrorBox({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="notice error" role="alert">
      <b>Could not load the news</b>
      <p>{message}</p>
      <button className="btn sm" onClick={onRetry}>Try again</button>
    </div>
  )
}

export function Empty({ title, children }: { title: string; children?: React.ReactNode }) {
  return (
    <div className="notice">
      <b>{title}</b>
      {children && <p>{children}</p>}
    </div>
  )
}

export function BackupBanner({ show }: { show: boolean }) {
  if (!show) return null
  return <div className="banner">Our main news service is busy, so these stories come from backup RSS feeds.</div>
}

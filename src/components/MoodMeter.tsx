import type { CSSProperties } from 'react'
import { MOOD_COLORS, MOOD_EMOJI } from '../lib/mood'
import type { Mood } from '../types'

export function MoodMeter({ mood }: { mood: Mood }) {
  return (
    <section className="mm" aria-label={`Estimated mood ${mood.score} out of 10, ${mood.label}`}>
      <div className="mmtop">
        <div className="emo"><span aria-hidden>{mood.emoji}</span><b>{mood.score}</b><small>/ 10</small></div>
        <div className="lbl">{mood.label}</div>
      </div>
      <div className="meter" aria-hidden>
        {MOOD_COLORS.map((c, i) => <i key={c} className={i + 1 === mood.score ? 'cur' : ''} style={{ '--c': c } as CSSProperties} />)}
      </div>
      <div className="scale" aria-hidden><span>{MOOD_EMOJI[0]} Sad</span><span>Neutral</span><span>Happy {MOOD_EMOJI[9]}</span></div>
      <p className="sub">Estimated from the wording of the article. It reflects the tone of the text, not whether the event itself is good or bad.</p>
    </section>
  )
}

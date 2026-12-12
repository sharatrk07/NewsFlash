import { lazy, Suspense, useEffect } from 'react'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Footer } from './components/Footer'
import { MoodFilter } from './components/MoodFilter'
import { RegionSwitch, TopBar } from './components/TopBar'
import { applyTheme, themeStore } from './lib/prefs'
import CategoryPage from './pages/Category'
import Home from './pages/Home'
import Search from './pages/Search'
import Saved from './pages/Saved'
import Briefing from './pages/Briefing'
import { SummaryDrawer } from './components/SummaryDrawer'

const NotFound = lazy(() => import('./pages/NotFound'))

export default function App() {
  const theme = themeStore.use()
  useEffect(() => applyTheme(theme), [theme])

  return (
    <BrowserRouter>
      <TopBar />
      <main className="wrap">
        <div className="filterbar">
          <RegionSwitch />
          <MoodFilter />
        </div>
        <Suspense fallback={null}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/c/:id" element={<CategoryPage />} />
            <Route path="/search" element={<Search />} />
            <Route path="/saved" element={<Saved />} />
            <Route path="/briefing" element={<Briefing />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </Suspense>
      </main>
      <Footer />
      <SummaryDrawer />
    </BrowserRouter>
  )
}

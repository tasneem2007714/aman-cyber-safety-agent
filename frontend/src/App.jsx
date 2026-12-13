import { useState } from 'react'
import { Routes, Route, Navigate, Outlet, useNavigate } from 'react-router-dom'
import Navbar from './components/Navbar.jsx'
import CamouflageCalculator from './components/CamouflageCalculator.jsx'
import Home from './pages/Home.jsx'
import Chat from './pages/Chat.jsx'
import Report from './pages/Report.jsx'
import CasesPage from './pages/CasesPage.jsx'
import EvidencePage from './pages/EvidencePage.jsx'
import useChat from './useChat.js'
import lock from './lock.js'

function ProtectedLayout({ locked, camoActive, onEnableCamo, onDisableCamo, chat }) {
  if (locked) {
    return <Navigate to="/camouflage" replace />
  }
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar
        camoActive={camoActive}
        onEnableCamo={onEnableCamo}
        onDisableCamo={onDisableCamo}
      />
      <main className="flex-1">
        <Outlet context={chat} />
      </main>
    </div>
  )
}

export default function App() {
  const navigate = useNavigate()
  const chat = useChat()
  const [locked, setLocked] = useState(() => lock.isLocked())
  const [camoActive, setCamoActive] = useState(() => lock.isCamoEnabled())

  const handleEnableCamo = () => {
    lock.lockNow()
    setLocked(true)
    navigate('/camouflage', { replace: true })
  }

  const handleDisableCamo = () => {
    lock.disableCamo()
    setCamoActive(false)
    setLocked(false)
  }

  return (
    <Routes>
      <Route
        path="/camouflage"
        element={
          <CamouflageCalculator
            onUnlock={() => {
              setCamoActive(lock.isCamoEnabled())
              setLocked(false)
              navigate('/', { replace: true })
            }}
          />
        }
      />
      <Route
        element={
          <ProtectedLayout
            locked={locked}
            camoActive={camoActive}
            onEnableCamo={handleEnableCamo}
            onDisableCamo={handleDisableCamo}
            chat={chat}
          />
        }
      >
        <Route path="/" element={<Home />} />
        <Route path="/chat" element={<Chat />} />
        <Route path="/report" element={<Report />} />
        <Route path="/cases" element={<CasesPage />} />
        <Route path="/evidence" element={<EvidencePage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

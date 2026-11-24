import { Route, Routes } from 'react-router'

function Home() {
  return <h1 className="p-6 text-2xl font-semibold">Healthcare Dashboard</h1>
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
    </Routes>
  )
}

export default App

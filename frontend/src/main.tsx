import { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'

type ProjectSummary = {
  project_id: number
  name: string
  description: string
  tech_stack: string[]
}

type ProjectListState =
  | { status: 'loading' }
  | { status: 'ready'; projects: ProjectSummary[] }
  | { status: 'error' }

function SavedProjects() {
  const [state, setState] = useState<ProjectListState>({ status: 'loading' })

  useEffect(() => {
    const controller = new AbortController()

    async function loadProjects() {
      try {
        const response = await fetch('/api/projects', { signal: controller.signal })
        if (!response.ok) {
          throw new Error(`Project request failed with status ${response.status}`)
        }

        const projects: ProjectSummary[] = await response.json()
        if (!Array.isArray(projects)) {
          throw new Error('Expected an array of projects')
        }
        if (!controller.signal.aborted) {
          setState({ status: 'ready', projects })
        }
      } catch {
        if (!controller.signal.aborted) {
          setState({ status: 'error' })
        }
      }
    }

    void loadProjects()
    return () => controller.abort()
  }, [])

  return (
    <section className="panel" aria-labelledby="saved-projects">
      <h2 id="saved-projects">Saved projects</h2>
      {state.status === 'loading' && <p className="list-status" role="status">Loading projects…</p>}
      {state.status === 'error' && (
        <p className="list-status" role="alert">Could not load projects. Check that the backend is running, then reload this page.</p>
      )}
      {state.status === 'ready' && (
        state.projects.length === 0
          ? <p className="list-status">No saved projects yet.</p>
          : (
            <ul className="project-list">
              {state.projects.map((project) => (
                <li key={project.project_id}>
                  <h3>{project.name}</h3>
                  <p>{project.description}</p>
                  <p className="project-technologies">{project.tech_stack.join(' · ')}</p>
                </li>
              ))}
            </ul>
          )
      )}
    </section>
  )
}

function App() {
  return (
    <main>
      <h1>Projects</h1>
      <div className="workspace">
        <section className="panel" aria-labelledby="new-project">
          <h2 id="new-project">New project</h2>
          <div className="fields">
            <label>
              Project name
              <input type="text" />
            </label>
            <label>
              Description
              <textarea rows={4} />
            </label>
          </div>
          <div className="actions">
            <button type="button" disabled>Save project</button>
            <p>Saving is unavailable in this preview.</p>
          </div>
        </section>
        <SavedProjects />
      </div>
    </main>
  )
}

createRoot(document.getElementById('root')!).render(<App />)

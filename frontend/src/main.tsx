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

type ListFieldProps = {
  name: string
  label: string
  itemLabel: string
}

function ListField({ name, label, itemLabel }: ListFieldProps) {
  const [items, setItems] = useState([{ id: 'first', value: '' }])

  function addItem() {
    const newItem = { id: crypto.randomUUID(), value: '' }
    setItems([...items, newItem])
  }

  function editItem(id: string, value: string) {
    setItems(items.map((item) => item.id === id ? { ...item, value } : item))
  }

  function removeItem(id: string) {
    setItems(items.filter((item) => item.id !== id))
  }

  return (
    <fieldset className="list-field">
      <legend>{label} (required)</legend>
      {items.map((item, index) => {
        const blank = item.value.length > 0 && item.value.trim() === ''
        const errorId = `${name}-${item.id}-error`
        return (
          <div key={item.id} className="list-entry">
            <input
              name={name}
              aria-label={`${itemLabel} ${index + 1}`}
              required
              pattern=".*\S.*"
              value={item.value}
              onChange={(event) => editItem(item.id, event.target.value)}
              aria-invalid={blank}
              aria-describedby={blank ? errorId : undefined}
            />
            {items.length > 1 && (
              <button
                type="button"
                aria-label={`Remove ${itemLabel} ${index + 1}`}
                onClick={() => removeItem(item.id)}
              >
                Remove
              </button>
            )}
            {blank && <p id={errorId} role="alert">Enter a {itemLabel} using more than spaces.</p>}
          </div>
        )
      })}
      <button type="button" onClick={addItem}>+ Add {itemLabel}</button>
    </fieldset>
  )
}

function ProjectForm() {
  const [name, setName] = useState('')
  const [projectType, setProjectType] = useState('personal')
  const [organization, setOrganization] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [isOngoing, setIsOngoing] = useState(true)
  const [description, setDescription] = useState('')
  const reversedDates = !isOngoing && endDate !== '' && endDate < startDate
  const organizationRequired = projectType !== 'personal'
  const missingOrganization = organizationRequired && organization.trim() === ''
  const blankName = name.length > 0 && name.trim() === ''
  const blankDescription = description.length > 0 && description.trim() === ''

  return (
    <section className="panel" aria-labelledby="new-project">
      <h2 id="new-project">New project</h2>
      <div className="fields">
        <label>
          Project name
          <input
            type="text"
            value={name}
            onChange={(event) => setName(event.target.value)}
            aria-invalid={blankName}
            aria-describedby={blankName ? 'name-error' : undefined}
          />
        </label>
        {blankName && (
          <p id="name-error" role="alert">Enter a project name using more than spaces.</p>
        )}
        <label>
          Project type
          <select value={projectType} onChange={(event) => setProjectType(event.target.value)}>
            <option value="personal">Personal</option>
            <option value="course">Course</option>
            <option value="company">Company</option>
            <option value="competition">Competition</option>
            <option value="other">Other</option>
          </select>
        </label>
        <label>
          Organization {organizationRequired ? '(required)' : '(optional)'}
          <input
            type="text"
            value={organization}
            onChange={(event) => setOrganization(event.target.value)}
            required={organizationRequired}
            aria-invalid={missingOrganization}
            aria-describedby={missingOrganization ? 'organization-error' : undefined}
          />
        </label>
        {missingOrganization && (
          <p id="organization-error" role="alert">Enter the school, company, or organizer.</p>
        )}
        <label>
          Start month (required)
          <input
            type="month"
            min="0001-01"
            max="9999-12"
            required
            value={startDate}
            onChange={(event) => setStartDate(event.target.value)}
          />
        </label>
        <label className="ongoing">
          <input
            type="checkbox"
            checked={isOngoing}
            onChange={(event) => setIsOngoing(event.target.checked)}
          />
          This project is ongoing
        </label>
        {!isOngoing && (
          <label>
            End month (required)
            <input
              type="month"
              min={startDate || '0001-01'}
              max="9999-12"
              required
              value={endDate}
              onChange={(event) => setEndDate(event.target.value)}
              aria-invalid={reversedDates}
              aria-describedby={reversedDates ? 'date-error' : undefined}
            />
          </label>
        )}
        {reversedDates && (
          <p id="date-error" role="alert">End month must be the same as or later than start month.</p>
        )}
        <label>
          Description
          <textarea
            rows={4}
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            aria-invalid={blankDescription}
            aria-describedby={blankDescription ? 'description-error' : undefined}
          />
        </label>
        {blankDescription && (
          <p id="description-error" role="alert">The description cannot contain only whitespace.</p>
        )}
        <ListField name="contributions" label="Contributions" itemLabel="contribution" />
        <ListField name="tech_stack" label="Tech stack" itemLabel="technology" />
      </div>
      <div className="actions">
        <button type="button" disabled>Save project</button>
        <p>Saving is unavailable in this preview.</p>
      </div>
    </section>
  )
}

function App() {
  return (
    <main>
      <h1>Projects</h1>
      <div className="workspace">
        <ProjectForm />
        <SavedProjects />
      </div>
    </main>
  )
}

createRoot(document.getElementById('root')!).render(<App />)

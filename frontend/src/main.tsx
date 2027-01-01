import { useEffect, useRef, useState, type FormEvent } from 'react'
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

type ListItem = { id: string; value: string }

type ListFieldProps = {
  items: ListItem[]
  setItems: (items: ListItem[]) => void
  name: string
  label: string
  itemLabel: string
}

function ListField({ name, label, itemLabel, items, setItems }: ListFieldProps) {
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

function ProjectForm({ onSaved, justSaved }: { onSaved: () => void; justSaved: boolean }) {
  const [showSuccess, setShowSuccess] = useState(justSaved)
  const [saving, setSaving] = useState(false)
  const submitting = useRef(false)
  const [error, setError] = useState('')
  const [name, setName] = useState('')
  const [projectType, setProjectType] = useState('personal')
  const [organization, setOrganization] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [isOngoing, setIsOngoing] = useState(true)
  const [description, setDescription] = useState('')
  const [contributions, setContributions] = useState([{ id: 'first', value: '' }])
  const [technologies, setTechnologies] = useState([{ id: 'first', value: '' }])
  const reversedDates = !isOngoing && endDate !== '' && endDate < startDate
  const organizationRequired = projectType !== 'personal'
  const missingOrganization = organizationRequired && organization.trim() === ''
  const blankName = name.length > 0 && name.trim() === ''
  const blankDescription = description.length > 0 && description.trim() === ''

  const project = {
    name,
    project_type: projectType,
    organization: organization === '' ? null : organization,
    start_date: startDate,
    end_date: isOngoing ? null : endDate,
    is_ongoing: isOngoing,
    description,
    contributions: contributions.map((item) => item.value),
    tech_stack: technologies.map((item) => item.value),
  }

  async function saveProject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (submitting.current || blankName || blankDescription || missingOrganization || reversedDates) {
      return
    }
    if (!window.confirm(`Save “${name}” to your projects?`)) return

    submitting.current = true
    setSaving(true)
    setError('')
    try {
      const response = await fetch('/api/projects', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ confirmed: true, project }),
      })
      if (response.status === 201) {
        onSaved()
        return
      }
      if (response.status === 422) {
        const { detail } = await response.json()
        setError(Array.isArray(detail)
          ? detail.map((issue) => `${issue.loc.slice(2).join('.') || 'Project'}: ${issue.msg}`).join(' ')
          : String(detail))
      } else {
        setError('Could not save the project. Check the backend and try again.')
      }
    } catch {
      setError('Save status unknown. Check the project list before submitting again.')
    } finally {
      submitting.current = false
      setSaving(false)
    }
  }

  return (
    <form className="panel" aria-labelledby="new-project" onSubmit={saveProject}>
      <h2 id="new-project">New project</h2>
      {showSuccess && <p role="status">Project saved.</p>}
      <fieldset className="fields" disabled={saving} onChange={() => {
        setShowSuccess(false)
        setError('')
      }}>
        <label>
          Project name
          <input
            type="text"
            required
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
            required
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            aria-invalid={blankDescription}
            aria-describedby={blankDescription ? 'description-error' : undefined}
          />
        </label>
        {blankDescription && (
          <p id="description-error" role="alert">The description cannot contain only whitespace.</p>
        )}
        <ListField
          name="contributions"
          label="Contributions"
          itemLabel="contribution"
          items={contributions}
          setItems={setContributions}
        />
        <ListField
          name="tech_stack"
          label="Tech stack"
          itemLabel="technology"
          items={technologies}
          setItems={setTechnologies}
        />
        <details className="draft-preview">
          <summary>Preview draft JSON</summary>
          <pre>{JSON.stringify({ confirmed: false, project }, null, 2)}</pre>
        </details>
      </fieldset>
      <div className="actions">
        <button type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save project'}</button>
        {error && <p role="alert">{error}</p>}
      </div>
    </form>
  )
}

function App() {
  const [saveCount, setSaveCount] = useState(0)
  return (
    <main>
      <h1>Projects</h1>
      <div className="workspace">
        <ProjectForm
          key={`form-${saveCount}`}
          justSaved={saveCount > 0}
          onSaved={() => setSaveCount((count) => count + 1)}
        />
        <SavedProjects key={`list-${saveCount}`} />
      </div>
    </main>
  )
}

createRoot(document.getElementById('root')!).render(<App />)

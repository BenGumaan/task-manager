import { useState, type SubmitEvent } from 'react'

import { PRIORITY_LABELS, STATUS_LABELS } from '../api/tasks'
import { SORT_LABELS, type TaskView } from '../pages/taskSearchParams'
import OptionList from './OptionList'

interface TaskFilterBarProps {
  view: TaskView
  /** Called with the name and the new value. An empty value removes the filter. */
  onChange: (name: 'status' | 'priority' | 'search' | 'sort', value: string) => void
}

function TaskFilterBar({ view, onChange }: TaskFilterBarProps) {
  const [search, setSearch] = useState(view.search)

  const handleSearch = (event: SubmitEvent<HTMLFormElement>) => {
    event.preventDefault()
    onChange('search', search.trim())
  }

  return (
    <div className="row filters">
      <form role="search" className="row search" onSubmit={handleSearch}>
        <input
          type="search"
          aria-label="Search in titles"
          placeholder="Search in titles"
          maxLength={200}
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
        <button type="submit">Search</button>
      </form>
      <label>
        Status
        <select
          value={view.status ?? ''}
          onChange={(event) => onChange('status', event.target.value)}
        >
          <option value="">All</option>
          <OptionList labels={STATUS_LABELS} />
        </select>
      </label>
      <label>
        Priority
        <select
          value={view.priority ?? ''}
          onChange={(event) => onChange('priority', event.target.value)}
        >
          <option value="">All</option>
          <OptionList labels={PRIORITY_LABELS} />
        </select>
      </label>
      <label>
        Sort by
        <select value={view.sort} onChange={(event) => onChange('sort', event.target.value)}>
          <OptionList labels={SORT_LABELS} />
        </select>
      </label>
    </div>
  )
}

export default TaskFilterBar

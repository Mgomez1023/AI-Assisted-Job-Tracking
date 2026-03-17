import { useEffect, useMemo, useState } from 'react';
import ApplicationFormModal from '../components/ApplicationFormModal';
import {
  createApplication,
  deleteApplication,
  getApplications,
  updateApplication,
} from '../api';
import { Application, ApplicationCreate, ApplicationStatus, STATUSES } from '../types';

type SortField = 'updated_at' | 'company' | 'date_applied' | 'status';

function formatDate(value: string | null): string {
  if (!value) {
    return '-';
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleDateString();
}

export default function DashboardPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState<ApplicationStatus | 'All'>('All');
  const [sortField, setSortField] = useState<SortField>('updated_at');
  const [sortAsc, setSortAsc] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingItem, setEditingItem] = useState<Application | null>(null);

  async function loadData() {
    setLoading(true);
    setError('');
    try {
      const rows = await getApplications();
      setApplications(rows);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to fetch applications.';
      setError(message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadData();
  }, []);

  const displayedRows = useMemo(() => {
    let rows = [...applications];
    if (filter !== 'All') {
      rows = rows.filter((item) => item.status === filter);
    }

    rows.sort((a, b) => {
      const factor = sortAsc ? 1 : -1;
      if (sortField === 'company') {
        return a.company.localeCompare(b.company) * factor;
      }
      if (sortField === 'status') {
        return a.status.localeCompare(b.status) * factor;
      }
      if (sortField === 'date_applied') {
        return (a.date_applied ?? '').localeCompare(b.date_applied ?? '') * factor;
      }
      return a.updated_at.localeCompare(b.updated_at) * factor;
    });

    return rows;
  }, [applications, filter, sortAsc, sortField]);

  async function handleCreate(payload: ApplicationCreate) {
    await createApplication(payload);
    await loadData();
  }

  async function handleEdit(payload: ApplicationCreate) {
    if (!editingItem) {
      return;
    }
    await updateApplication(editingItem.id, payload);
    await loadData();
  }

  async function handleDelete(id: number) {
    const ok = window.confirm('Delete this application row?');
    if (!ok) {
      return;
    }

    try {
      await deleteApplication(id);
      await loadData();
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to delete row.';
      setError(message);
    }
  }

  function openQuickAdd() {
    setEditingItem(null);
    setIsModalOpen(true);
  }

  function openEdit(item: Application) {
    setEditingItem(item);
    setIsModalOpen(true);
  }

  return (
    <section>
      <div className="toolbar">
        <div className="chip-row">
          <button
            className={`chip ${filter === 'All' ? 'active' : ''}`}
            onClick={() => setFilter('All')}
          >
            All
          </button>
          {STATUSES.map((status) => (
            <button
              key={status}
              className={`chip ${filter === status ? 'active' : ''}`}
              onClick={() => setFilter(status)}
            >
              {status}
            </button>
          ))}
        </div>

        <div className="row-actions">
          <label className="inline-control">
            Sort
            <select value={sortField} onChange={(e) => setSortField(e.target.value as SortField)}>
              <option value="updated_at">Last Updated</option>
              <option value="company">Company</option>
              <option value="date_applied">Date Applied</option>
              <option value="status">Status</option>
            </select>
          </label>
          <button className="button muted" onClick={() => setSortAsc((prev) => !prev)}>
            {sortAsc ? 'Ascending' : 'Descending'}
          </button>
          <button className="button primary" onClick={openQuickAdd}>
            Quick Add Row
          </button>
        </div>
      </div>

      {error && <p className="error-text">{error}</p>}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Company</th>
              <th>Job Title</th>
              <th>Date Applied</th>
              <th>Status</th>
              <th>Link</th>
              <th>Notes</th>
              <th>Last Updated</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={8}>Loading...</td>
              </tr>
            ) : displayedRows.length === 0 ? (
              <tr>
                <td colSpan={8}>No applications yet.</td>
              </tr>
            ) : (
              displayedRows.map((row) => (
                <tr key={row.id}>
                  <td>{row.company}</td>
                  <td>{row.job_title}</td>
                  <td>{row.date_applied || '-'}</td>
                  <td>
                    <span className={`status status-${row.status.replace(/\s+/g, '-').toLowerCase()}`}>
                      {row.status}
                    </span>
                  </td>
                  <td>
                    {row.link ? (
                      <a href={row.link} target="_blank" rel="noreferrer">
                        Link
                      </a>
                    ) : (
                      '-'
                    )}
                  </td>
                  <td className="notes-cell">{row.notes || '-'}</td>
                  <td>{formatDate(row.updated_at)}</td>
                  <td>
                    <div className="row-actions">
                      <button className="button small muted" onClick={() => openEdit(row)}>
                        Edit
                      </button>
                      <button className="button small danger" onClick={() => handleDelete(row.id)}>
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <ApplicationFormModal
        open={isModalOpen}
        title={editingItem ? 'Edit Application' : 'Add Application'}
        initialData={editingItem}
        onClose={() => setIsModalOpen(false)}
        onSubmit={editingItem ? handleEdit : handleCreate}
      />
    </section>
  );
}

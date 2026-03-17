import { FormEvent, useEffect, useState } from 'react';
import { Application, ApplicationCreate, ApplicationStatus, STATUSES } from '../types';

interface Props {
  open: boolean;
  title: string;
  initialData?: Application | null;
  onClose: () => void;
  onSubmit: (payload: ApplicationCreate) => Promise<void>;
}

export default function ApplicationFormModal({
  open,
  title,
  initialData,
  onClose,
  onSubmit,
}: Props) {
  const [company, setCompany] = useState('');
  const [jobTitle, setJobTitle] = useState('');
  const [dateApplied, setDateApplied] = useState('');
  const [status, setStatus] = useState<ApplicationStatus>('Maybe Apply');
  const [link, setLink] = useState('');
  const [notes, setNotes] = useState('');
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!open) {
      return;
    }

    setCompany(initialData?.company ?? '');
    setJobTitle(initialData?.job_title ?? '');
    setDateApplied(initialData?.date_applied ?? '');
    setStatus(initialData?.status ?? 'Maybe Apply');
    setLink(initialData?.link ?? '');
    setNotes(initialData?.notes ?? '');
    setError('');
  }, [open, initialData]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!company.trim() || !jobTitle.trim()) {
      setError('Company and Job Title are required.');
      return;
    }

    setSaving(true);
    setError('');
    try {
      await onSubmit({
        company: company.trim(),
        job_title: jobTitle.trim(),
        date_applied: dateApplied.trim(),
        status,
        link: link.trim(),
        notes: notes.trim(),
      });
      onClose();
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to save application.';
      setError(message);
    } finally {
      setSaving(false);
    }
  }

  if (!open) {
    return null;
  }

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true">
      <form className="modal" onSubmit={handleSubmit}>
        <h2>{title}</h2>

        <label>
          Company
          <input value={company} onChange={(e) => setCompany(e.target.value)} />
        </label>

        <label>
          Job Title
          <input value={jobTitle} onChange={(e) => setJobTitle(e.target.value)} />
        </label>

        <label>
          Date Applied
          <input
            type="date"
            value={dateApplied}
            onChange={(e) => setDateApplied(e.target.value)}
          />
        </label>

        <label>
          Status
          <select value={status} onChange={(e) => setStatus(e.target.value as ApplicationStatus)}>
            {STATUSES.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>

        <label>
          Link
          <input value={link} onChange={(e) => setLink(e.target.value)} />
        </label>

        <label>
          Notes
          <textarea value={notes} onChange={(e) => setNotes(e.target.value)} rows={3} />
        </label>

        {error && <p className="error-text">{error}</p>}

        <div className="modal-actions">
          <button type="button" className="button muted" onClick={onClose} disabled={saving}>
            Cancel
          </button>
          <button type="submit" className="button primary" disabled={saving}>
            {saving ? 'Saving...' : 'Save'}
          </button>
        </div>
      </form>
    </div>
  );
}

import { AIAction } from '../types';

interface Props {
  proposal: AIAction;
  onApply: () => Promise<void>;
  onCancel: () => void;
  busy: boolean;
}

export default function AIActionConfirmation({ proposal, onApply, onCancel, busy }: Props) {
  return (
    <div className="card confirmation-card">
      <h3>Proposed Tracker Action</h3>
      <p>
        <strong>Action:</strong> <code>{proposal.action}</code>
      </p>
      <pre>{JSON.stringify(proposal.payload, null, 2)}</pre>
      <div className="row-actions">
        <button className="button primary" onClick={onApply} disabled={busy}>
          {busy ? 'Applying...' : 'Apply change'}
        </button>
        <button className="button muted" onClick={onCancel} disabled={busy}>
          Cancel
        </button>
      </div>
    </div>
  );
}

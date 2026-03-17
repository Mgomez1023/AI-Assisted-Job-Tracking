import { FormEvent, useEffect, useState } from 'react';
import {
  aiChat,
  applyAiAction,
  createApplication,
  getAiStatus,
  getResume,
  jobIntake,
  resumeReview,
  saveResume,
  uploadResumePdf,
} from '../api';
import AIActionConfirmation from '../components/AIActionConfirmation';
import {
  AIAction,
  ApplicationStatus,
  ChatMessage,
  JobIntakeResponse,
  ResumeReviewResponse,
} from '../types';

type Tab = 'resume' | 'job' | 'chat';

function todayDate(): string {
  return new Date().toISOString().slice(0, 10);
}

export default function AssistantPage() {
  const [tab, setTab] = useState<Tab>('resume');
  const [mockMode, setMockMode] = useState(false);
  const [aiModel, setAiModel] = useState('');

  const [resumeText, setResumeText] = useState('');
  const [resumePdf, setResumePdf] = useState<File | null>(null);
  const [resumePrompt, setResumePrompt] = useState('');
  const [reviewResult, setReviewResult] = useState<ResumeReviewResponse | null>(null);

  const [jobText, setJobText] = useState('');
  const [jobUrl, setJobUrl] = useState('');
  const [jobResult, setJobResult] = useState<JobIntakeResponse | null>(null);

  const [chatInput, setChatInput] = useState('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [pendingAction, setPendingAction] = useState<AIAction | null>(null);

  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    async function loadInitialState() {
      try {
        const [status] = await Promise.all([getAiStatus()]);
        setMockMode(status.mock_mode);
        setAiModel(status.model);
      } catch {
        // Ignore banner status failure and continue loading remaining UI.
      }

      try {
        const resume = await getResume();
        setResumeText(resume.content);
      } catch {
        // Resume may not exist yet.
      }
    }

    void loadInitialState();
  }, []);

  async function handleSaveResume() {
    if (!resumeText.trim()) {
      setError('Paste your resume text first.');
      return;
    }

    setBusy(true);
    setError('');
    setInfo('');
    try {
      await saveResume(resumeText.trim());
      setInfo('Resume saved as current resume.');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to save resume.';
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  async function handleRunReview() {
    setBusy(true);
    setError('');
    setInfo('');
    try {
      const result = await resumeReview(resumePrompt.trim());
      setReviewResult(result);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to run resume review.';
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  async function handlePdfUpload() {
    if (!resumePdf) {
      setError('Choose a PDF file first.');
      return;
    }

    const isPdf =
      resumePdf.type === 'application/pdf' || resumePdf.name.toLowerCase().endsWith('.pdf');
    if (!isPdf) {
      setError('Only PDF files are supported.');
      return;
    }

    setBusy(true);
    setError('');
    setInfo('');
    try {
      const result = await uploadResumePdf(resumePdf);
      setResumeText(result.resume.content);
      setReviewResult(result.insights);
      setMockMode(result.insights.mock_mode);
      setInfo('PDF uploaded. Insights were generated and saved for future job matching.');
      setResumePdf(null);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to upload resume PDF.';
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  async function handleJobIntake(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError('');
    setInfo('');
    try {
      const result = await jobIntake(jobText.trim(), jobUrl.trim());
      setJobResult(result);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to run job intake.';
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  async function addJobToTracker(status: ApplicationStatus) {
    if (!jobResult) {
      return;
    }

    setBusy(true);
    setError('');
    setInfo('');
    try {
      await createApplication({
        company: jobResult.company,
        job_title: jobResult.title,
        date_applied: status === 'Applied' ? todayDate() : '',
        status,
        link: jobUrl,
        notes: jobResult.suggested_notes,
      });
      setInfo(`Added to tracker as ${status}.`);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to add tracker row.';
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  async function sendChat(event: FormEvent) {
    event.preventDefault();
    if (!chatInput.trim()) {
      return;
    }

    const nextMessages: ChatMessage[] = [...messages, { role: 'user', content: chatInput.trim() }];
    setMessages(nextMessages);
    setChatInput('');
    setBusy(true);
    setError('');
    setInfo('');

    try {
      const response = await aiChat(nextMessages);
      const assistantMessage: ChatMessage = { role: 'assistant', content: response.message };
      setMessages([...nextMessages, assistantMessage]);
      setPendingAction(response.proposed_action);
      setMockMode(response.mock_mode);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to send chat.';
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  async function applyPendingAction() {
    if (!pendingAction) {
      return;
    }

    setBusy(true);
    setError('');
    setInfo('');
    try {
      await applyAiAction(pendingAction);
      setPendingAction(null);
      setInfo('AI action applied successfully.');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to apply AI action.';
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="assistant-layout">
      {mockMode && (
        <div className="banner">
          AI in mock mode. Set <code>AI_API_KEY</code> to enable live model responses.
        </div>
      )}

      <div className="tab-row">
        <button className={`tab ${tab === 'resume' ? 'active' : ''}`} onClick={() => setTab('resume')}>
          Resume Review
        </button>
        <button className={`tab ${tab === 'job' ? 'active' : ''}`} onClick={() => setTab('job')}>
          Job Intake
        </button>
        <button className={`tab ${tab === 'chat' ? 'active' : ''}`} onClick={() => setTab('chat')}>
          Chat
        </button>
      </div>

      {error && <p className="error-text">{error}</p>}
      {info && <p className="success-text">{info}</p>}

      {tab === 'resume' && (
        <div className="panel-grid">
          <div className="card">
            <h2>Current Resume</h2>
            <p>Paste resume text or upload a PDF. Upload auto-generates and stores insights.</p>
            <label>
              Upload Resume PDF
              <input
                type="file"
                accept=".pdf,application/pdf"
                onChange={(e) => setResumePdf(e.target.files?.[0] ?? null)}
              />
            </label>
            <div className="row-actions">
              <button className="button muted" onClick={handlePdfUpload} disabled={busy}>
                Upload PDF + Analyze
              </button>
              {resumePdf && <span>{resumePdf.name}</span>}
            </div>
            <textarea
              value={resumeText}
              onChange={(e) => setResumeText(e.target.value)}
              rows={14}
              placeholder="Paste resume text..."
            />
            <div className="row-actions">
              <button className="button primary" onClick={handleSaveResume} disabled={busy}>
                Save Resume
              </button>
            </div>
          </div>

          <div className="card">
            <h2>AI Resume Review</h2>
            <p>
              Model: <code>{aiModel || 'Unknown'}</code>
            </p>
            <label>
              Optional focus prompt
              <input
                value={resumePrompt}
                onChange={(e) => setResumePrompt(e.target.value)}
                placeholder="e.g., optimize for backend roles"
              />
            </label>
            <button className="button primary" onClick={handleRunReview} disabled={busy}>
              Run Review
            </button>

            {reviewResult && (
              <div className="result-block">
                <h3>Summary</h3>
                <p>{reviewResult.summary}</p>

                <h3>Feedback</h3>
                <ul>
                  {reviewResult.feedback.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>

                <h3>ATS Issues</h3>
                <ul>
                  {reviewResult.ats_issues.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>

                <h3>Rewrite Suggestions</h3>
                <ul>
                  {reviewResult.rewrite_suggestions.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>

                <h3>Ideal Job Types</h3>
                <ul>
                  {reviewResult.ideal_job_types.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}

      {tab === 'job' && (
        <div className="panel-grid">
          <form className="card" onSubmit={handleJobIntake}>
            <h2>Job Post Intake</h2>
            <label>
              Job URL (optional)
              <input value={jobUrl} onChange={(e) => setJobUrl(e.target.value)} placeholder="https://..." />
            </label>
            <label>
              Job Description
              <textarea
                rows={14}
                value={jobText}
                onChange={(e) => setJobText(e.target.value)}
                placeholder="Optional: paste job description text..."
              />
            </label>
            <button className="button primary" type="submit" disabled={busy}>
              Analyze Job
            </button>
          </form>

          <div className="card">
            <h2>Intake Output</h2>
            {!jobResult ? (
              <p>No analysis yet.</p>
            ) : (
              <div className="result-block">
                <p>
                  <strong>Company:</strong> {jobResult.company}
                </p>
                <p>
                  <strong>Title:</strong> {jobResult.title}
                </p>
                <p>
                  <strong>Skills:</strong> {jobResult.key_skills.join(', ') || '-'}
                </p>
                <p>
                  <strong>Seniority:</strong> {jobResult.seniority}
                </p>
                <p>
                  <strong>Location/Remote:</strong> {jobResult.location_remote}
                </p>
                <p>
                  <strong>Match Score:</strong> {jobResult.match_score}/100
                </p>
                <p>
                  <strong>Match Notes:</strong> {jobResult.match_notes}
                </p>
                <p>
                  <strong>Next:</strong> Add this to tracker as Applied or Maybe Apply?
                </p>
                <div className="row-actions">
                  <button className="button primary" onClick={() => addJobToTracker('Applied')} disabled={busy}>
                    Add as Applied
                  </button>
                  <button className="button muted" onClick={() => addJobToTracker('Maybe Apply')} disabled={busy}>
                    Add as Maybe Apply
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {tab === 'chat' && (
        <div className="chat-layout">
          <div className="chat-log card">
            <h2>AI Chat</h2>
            {messages.length === 0 ? (
              <p>Start by asking the assistant to summarize applications, suggest updates, or append notes.</p>
            ) : (
              <ul className="chat-messages">
                {messages.map((msg, index) => (
                  <li key={`${msg.role}-${index}`} className={`chat-msg ${msg.role}`}>
                    <strong>{msg.role === 'user' ? 'You' : 'Assistant'}:</strong> {msg.content}
                  </li>
                ))}
              </ul>
            )}

            <form className="chat-input" onSubmit={sendChat}>
              <input
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                placeholder="Ask the assistant..."
              />
              <button className="button primary" type="submit" disabled={busy}>
                Send
              </button>
            </form>
          </div>

          {pendingAction && (
            <AIActionConfirmation
              proposal={pendingAction}
              onApply={applyPendingAction}
              onCancel={() => setPendingAction(null)}
              busy={busy}
            />
          )}
        </div>
      )}
    </section>
  );
}

import React, { useState } from 'react';
import { incidentApi } from '../services/api';
import { IncidentFeedback, SeverityLevel, IncidentCategory } from '../types/incident';

interface Props {
  incidentId: string;
  onSuccess: () => void;
}

export const FeedbackForm: React.FC<Props> = ({ incidentId, onSuccess }) => {
  const [feedback, setFeedback] = useState<IncidentFeedback>({});
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await incidentApi.addFeedback(incidentId, feedback);
      alert('Feedback submitted successfully!');
      onSuccess();
    } catch (error) {
      alert('Failed to submit feedback');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <h3>Provide Feedback</h3>
      <form onSubmit={handleSubmit} style={styles.form}>
        <select
          value={feedback.severity || ''}
          onChange={(e) => setFeedback({ ...feedback, severity: e.target.value as SeverityLevel })}
          style={styles.input}
        >
          <option value="">Override Severity</option>
          <option value="P0">P0</option>
          <option value="P1">P1</option>
          <option value="P2">P2</option>
          <option value="P3">P3</option>
          <option value="P4">P4</option>
        </select>
        <select
          value={feedback.category || ''}
          onChange={(e) => setFeedback({ ...feedback, category: e.target.value as IncidentCategory })}
          style={styles.input}
        >
          <option value="">Override Category</option>
          <option value="infrastructure">Infrastructure</option>
          <option value="application">Application</option>
          <option value="network">Network</option>
          <option value="database">Database</option>
          <option value="security">Security</option>
          <option value="other">Other</option>
        </select>
        <textarea
          placeholder="Feedback Notes"
          value={feedback.feedback_notes || ''}
          onChange={(e) => setFeedback({ ...feedback, feedback_notes: e.target.value })}
          style={styles.textarea}
        />
        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? 'Submitting...' : 'Submit Feedback'}
        </button>
      </form>
    </div>
  );
};

const styles = {
  container: { marginTop: '20px', padding: '15px', backgroundColor: '#f9f9f9', borderRadius: '4px' },
  form: { display: 'flex', flexDirection: 'column' as const, gap: '10px' },
  input: { padding: '8px', fontSize: '14px', border: '1px solid #ccc', borderRadius: '4px' },
  textarea: { padding: '8px', fontSize: '14px', border: '1px solid #ccc', borderRadius: '4px', minHeight: '60px' },
  button: { padding: '10px', fontSize: '14px', backgroundColor: '#28a745', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
};

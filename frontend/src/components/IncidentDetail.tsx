import React, { useEffect, useState } from 'react';
import { incidentApi } from '../services/api';
import { Incident } from '../types/incident';
import { FeedbackForm } from './FeedbackForm';

interface Props {
  incidentId: string;
  onBack: () => void;
}

export const IncidentDetail: React.FC<Props> = ({ incidentId, onBack }) => {
  const [incident, setIncident] = useState<Incident | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadIncident();
    const interval = setInterval(loadIncident, 3000);
    return () => clearInterval(interval);
  }, [incidentId]);

  const loadIncident = async () => {
    try {
      const data = await incidentApi.getIncident(incidentId);
      setIncident(data);
    } catch (error) {
      console.error('Failed to load incident', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading...</div>;
  if (!incident) return <div>Incident not found</div>;

  return (
    <div style={styles.container}>
      <button onClick={onBack} style={styles.backButton}>← Back</button>
      <h2>{incident.title}</h2>
      <div style={styles.section}>
        <h3>Details</h3>
        <p><strong>Service:</strong> {incident.service}</p>
        <p><strong>Reporter:</strong> {incident.reporter}</p>
        <p><strong>Status:</strong> {incident.status}</p>
        <p><strong>Description:</strong> {incident.description}</p>
      </div>

      {incident.ai_classification && (
        <div style={styles.section}>
          <h3>AI Classification</h3>
          <p><strong>Severity:</strong> {incident.ai_classification.severity}</p>
          <p><strong>Category:</strong> {incident.ai_classification.category}</p>
          <p><strong>Confidence:</strong> {incident.ai_classification.confidence?.toFixed(2)}</p>
          {incident.ai_classification.summary && (
            <p><strong>Summary:</strong> {incident.ai_classification.summary}</p>
          )}
          {incident.ai_classification.recommended_actions && (
            <div>
              <strong>Recommended Actions:</strong>
              <ul>
                {incident.ai_classification.recommended_actions.map((action, i) => (
                  <li key={i}>{action}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      <FeedbackForm incidentId={incidentId} onSuccess={loadIncident} />
    </div>
  );
};

const styles = {
  container: { padding: '20px', maxWidth: '800px', margin: '0 auto' },
  backButton: { padding: '8px 16px', marginBottom: '20px', cursor: 'pointer' },
  section: { marginTop: '20px', padding: '15px', backgroundColor: '#f5f5f5', borderRadius: '4px' },
};

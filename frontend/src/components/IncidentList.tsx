import React, { useEffect, useState } from 'react';
import { incidentApi } from '../services/api';
import { Incident } from '../types/incident';

interface Props {
  onSelectIncident: (id: string) => void;
  refresh: number;
}

export const IncidentList: React.FC<Props> = ({ onSelectIncident, refresh }) => {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadIncidents();
  }, [refresh]);

  const loadIncidents = async () => {
    try {
      const data = await incidentApi.listIncidents({ limit: 50 });
      setIncidents(data);
    } catch (error) {
      console.error('Failed to load incidents', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div style={styles.container}>
      <h2>Incidents</h2>
      <table style={styles.table}>
        <thead>
          <tr>
            <th>Title</th>
            <th>Service</th>
            <th>Status</th>
            <th>Severity</th>
            <th>Category</th>
            <th>Created</th>
          </tr>
        </thead>
        <tbody>
          {incidents.map((incident) => (
            <tr
              key={incident._id || incident.id}
              onClick={() => onSelectIncident(incident._id || incident.id!)}
              style={styles.row}
            >
              <td>{incident.title}</td>
              <td>{incident.service}</td>
              <td>{incident.status}</td>
              <td>{incident.severity || 'N/A'}</td>
              <td>{incident.category || 'N/A'}</td>
              <td>{new Date(incident.created_at).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

const styles = {
  container: { padding: '20px' },
  table: { width: '100%', borderCollapse: 'collapse' as const, marginTop: '20px' },
  row: { cursor: 'pointer', borderBottom: '1px solid #ddd' },
};

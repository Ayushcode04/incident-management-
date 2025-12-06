import React, { useState } from 'react';
import { incidentApi } from '../services/api';
import { IncidentCreate } from '../types/incident';

interface Props {
  onSuccess: () => void;
}

export const IncidentForm: React.FC<Props> = ({ onSuccess }) => {
  const [formData, setFormData] = useState<IncidentCreate>({
    title: '',
    description: '',
    service: '',
    reporter: '',
    tags: [],
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await incidentApi.createIncident(formData);
      alert('Incident created successfully!');
      setFormData({ title: '', description: '', service: '', reporter: '', tags: [] });
      onSuccess();
    } catch (error) {
      alert('Failed to create incident');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      <h2>Create New Incident</h2>
      <input
        type="text"
        placeholder="Title"
        value={formData.title}
        onChange={(e) => setFormData({ ...formData, title: e.target.value })}
        required
        style={styles.input}
      />
      <textarea
        placeholder="Description"
        value={formData.description}
        onChange={(e) => setFormData({ ...formData, description: e.target.value })}
        required
        style={styles.textarea}
      />
      <input
        type="text"
        placeholder="Service"
        value={formData.service}
        onChange={(e) => setFormData({ ...formData, service: e.target.value })}
        required
        style={styles.input}
      />
      <input
        type="email"
        placeholder="Reporter Email"
        value={formData.reporter}
        onChange={(e) => setFormData({ ...formData, reporter: e.target.value })}
        required
        style={styles.input}
      />
      <button type="submit" disabled={loading} style={styles.button}>
        {loading ? 'Creating...' : 'Create Incident'}
      </button>
    </form>
  );
};

const styles = {
  form: { display: 'flex', flexDirection: 'column' as const, gap: '10px', maxWidth: '600px', margin: '20px auto' },
  input: { padding: '10px', fontSize: '14px', border: '1px solid #ccc', borderRadius: '4px' },
  textarea: { padding: '10px', fontSize: '14px', border: '1px solid #ccc', borderRadius: '4px', minHeight: '100px' },
  button: { padding: '12px', fontSize: '16px', backgroundColor: '#007bff', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
};

import React, { useState } from 'react';
import { IncidentList } from './components/IncidentList';
import { IncidentDetail } from './components/IncidentDetail';
import { IncidentForm } from './components/IncidentForm';

type View = 'list' | 'detail' | 'create';

function App() {
  const [view, setView] = useState<View>('list');
  const [selectedIncidentId, setSelectedIncidentId] = useState<string>('');
  const [refresh, setRefresh] = useState(0);

  const handleSelectIncident = (id: string) => {
    setSelectedIncidentId(id);
    setView('detail');
  };

  const handleBack = () => {
    setView('list');
    setRefresh(prev => prev + 1);
  };

  const handleCreateSuccess = () => {
    setView('list');
    setRefresh(prev => prev + 1);
  };

  return (
    <div style={styles.app}>
      <header style={styles.header}>
        <h1>Incident Management System</h1>
        <nav style={styles.nav}>
          <button onClick={() => setView('list')} style={styles.navButton}>Incidents</button>
          <button onClick={() => setView('create')} style={styles.navButton}>Create New</button>
        </nav>
      </header>
      <main style={styles.main}>
        {view === 'list' && (
          <IncidentList onSelectIncident={handleSelectIncident} refresh={refresh} />
        )}
        {view === 'detail' && (
          <IncidentDetail incidentId={selectedIncidentId} onBack={handleBack} />
        )}
        {view === 'create' && (
          <IncidentForm onSuccess={handleCreateSuccess} />
        )}
      </main>
    </div>
  );
}

const styles = {
  app: { minHeight: '100vh', backgroundColor: '#f0f0f0' },
  header: { backgroundColor: '#282c34', color: 'white', padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' },
  nav: { display: 'flex', gap: '10px' },
  navButton: { padding: '10px 20px', backgroundColor: '#61dafb', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '14px' },
  main: { padding: '20px' },
};

export default App;

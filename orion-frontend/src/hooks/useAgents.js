import { useState, useEffect } from 'react';
import { fetchWithAuth, ENDPOINTS } from '../utils/api';

export function useAgents() {
  const [agents, setAgents] = useState([]);
  const [agentsLoading, setAgentsLoading] = useState(true);
  const [agentsError, setAgentsError] = useState(null);

  useEffect(() => {
    let active = true;

    (async () => {
      try {
        setAgentsLoading(true);
        const res = await fetchWithAuth(ENDPOINTS.agents);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        if (active) {
          setAgents(data);
          setAgentsError(null);
        }
      } catch (err) {
        if (active) setAgentsError(err.message);
      } finally {
        if (active) setAgentsLoading(false);
      }
    })();

    return () => {
      active = false;
    };
  }, []);

  return { agents, agentsLoading, agentsError };
}

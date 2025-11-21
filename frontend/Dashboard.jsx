import React, { useState, useEffect } from 'react';

const Dashboard = () => {
  const [robotStatus, setRobotStatus] = useState({
    battery: 100,
    position: { x: 0, y: 0 },
    status: 'idle'
  });

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const response = await fetch('/api/robot/status');
        const data = await response.json();
        setRobotStatus(data);
      } catch (error) {
        console.error('Status fetch error:', error);
      }
    };

    const interval = setInterval(fetchStatus, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{ padding: '20px', fontFamily: 'Arial, sans-serif', background: '#1a1a1a', color: 'white', minHeight: '100vh' }}>
      <h1>🌙 LunarBot Dashboard</h1>
      <div style={{ marginTop: '20px', padding: '20px', background: '#2a2a2a', borderRadius: '10px' }}>
        <h2>Robot Status</h2>
        <p>Battery: {robotStatus.battery}%</p>
        <p>Position: ({robotStatus.position.x.toFixed(1)}, {robotStatus.position.y.toFixed(1)})</p>
        <p>Status: {robotStatus.status}</p>
      </div>
    </div>
  );
};

export default Dashboard;

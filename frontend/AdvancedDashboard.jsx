import React, { useState, useEffect } from 'react';
import './AdvancedDashboard.css';

const AdvancedDashboard = () => {
  const [robotStatus, setRobotStatus] = useState({
    position: { x: 0, y: 0, theta: 0 },
    battery: 100,
    status: 'idle',
    speed: 0
  });
  const [cameraFeed, setCameraFeed] = useState(null);
  const [lidarData, setLidarData] = useState([]);
  const [navigationGoals, setNavigationGoals] = useState([]);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const response = await fetch('/api/robot/status');
        const data = await response.json();
        setRobotStatus(data);
      } catch (error) {
        console.error('Error fetching robot status:', error);
      }
    };

    const interval = setInterval(fetchStatus, 1000);
    return () => clearInterval(interval);
  }, []);

  const handleMoveRobot = async (direction) => {
    const commands = {
      forward: { linear_x: 0.5, angular_z: 0 },
      backward: { linear_x: -0.5, angular_z: 0 },
      left: { linear_x: 0, angular_z: 0.5 },
      right: { linear_x: 0, angular_z: -0.5 }
    };

    try {
      await fetch('/api/robot/move', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(commands[direction])
      });
    } catch (error) {
      console.error('Error sending movement command:', error);
    }
  };

  const handleNavigate = async (x, y) => {
    try {
      await fetch('/api/robot/navigate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ x, y, theta: 0 })
      });
    } catch (error) {
      console.error('Error sending navigation goal:', error);
    }
  };

  return (
    <div className="advanced-dashboard">
      <header className="dashboard-header">
        <h1>🚀 LunarBot Advanced Control Dashboard</h1>
        <p>Real-time autonomous rover control and monitoring</p>
      </header>

      <div className="dashboard-grid">
        {/* Control Panel */}
        <section className="control-panel">
          <h2>🎮 Robot Control</h2>
          <div className="control-buttons">
            <button onClick={() => handleMoveRobot('forward')} className="btn-forward">↑ Forward</button>
            <button onClick={() => handleMoveRobot('backward')} className="btn-backward">↓ Backward</button>
            <button onClick={() => handleMoveRobot('left')} className="btn-left">← Left</button>
            <button onClick={() => handleMoveRobot('right')} className="btn-right">→ Right</button>
          </div>
        </section>

        {/* Status Panel */}
        <section className="status-panel">
          <h2>📊 Robot Status</h2>
          <div className="status-item">
            <span>Position:</span>
            <span className="value">({robotStatus.position.x.toFixed(1)}, {robotStatus.position.y.toFixed(1)})</span>
          </div>
          <div className="status-item">
            <span>Heading:</span>
            <span className="value">{robotStatus.position.theta.toFixed(1)}°</span>
          </div>
          <div className="status-item">
            <span>Battery:</span>
            <span className="value">{robotStatus.battery.toFixed(1)}%</span>
          </div>
          <div className="status-item">
            <span>Status:</span>
            <span className="value">{robotStatus.status}</span>
          </div>
        </section>
      </div>
    </div>
  );
};

export default AdvancedDashboard;

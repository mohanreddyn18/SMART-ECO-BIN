import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import { api } from '../../services/api';
import {
  FiTrendingUp,
  FiAlertCircle,
  FiInfo,
  FiCheckCircle,
  FiRefreshCw,
  FiCamera,
  FiShield
} from 'react-icons/fi';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend
);

export default function PredictionsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const result = await api.getPredictiveInsights();
      setData(result);
    } catch (err) {
      setError(err.message || 'Failed to retrieve predictive insights telemetry.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const sufficientData = data?.sufficientData || false;
  const currentEvents = data?.currentEvents || 0;
  const requiredEvents = data?.requiredEvents || 100;
  const readinessPct = data?.readinessPct || 0;

  const forecastData = {
    labels: data?.forecast?.map((f) => f.label) || ['Day +1', 'Day +2', 'Day +3', 'Day +4', 'Day +5', 'Day +6', 'Day +7'],
    datasets: [
      {
        label: 'ARIMA / Linear Regression Forecast',
        data: data?.forecast?.map((f) => f.value) || [],
        borderColor: '#0284c7',
        backgroundColor: 'rgba(2, 132, 199, 0.1)',
        tension: 0.3,
        fill: true
      }
    ]
  };

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 className="page-title">Statistical Predictive Inflow Forecasting</h1>
          <p className="page-subtitle">
            Time-series generation forecasting and category demand projections based on empirical baseline telemetry
          </p>
        </div>
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button
            type="button"
            className="btn btn-outline"
            onClick={loadData}
            disabled={loading}
            style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}
          >
            <FiRefreshCw className={loading ? 'spin' : ''} /> Refresh
          </button>
          <Link to="/detect" className="btn btn-primary" style={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
            <FiCamera /> Record Inflow
          </Link>
        </div>
      </div>

      {/* Scientific Validation & Data Integrity Banner */}
      <div className="alert alert-info" style={{ marginBottom: '1.25rem', fontSize: '0.85rem' }}>
        <strong>Data Integrity Standard:</strong> Predictive algorithms (ARIMA, Prophet, and linear trend regressions)
        mandate a minimum baseline of continuous classification telemetry ({requiredEvents} verified events) to establish
        statistically sound seasonality and trend parameters. In compliance with public audit rules, synthetic projections
        are not presented without empirical support.
      </div>

      {/* Error Alert */}
      {error && (
        <div className="alert alert-danger" style={{ marginBottom: '1.25rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <strong>Service Communication Error:</strong> {error}
          </div>
          <button type="button" className="btn btn-outline" onClick={loadData} style={{ fontSize: '0.8rem', padding: '0.3rem 0.6rem' }}>
            Retry
          </button>
        </div>
      )}

      {/* Loading Skeleton */}
      {loading && !data && (
        <div className="card" style={{ textAlign: 'center', padding: '3.5rem 1rem' }}>
          <div className="spinner" style={{ width: '32px', height: '32px', margin: '0 auto 1rem auto' }}></div>
          <h3>Auditing Telemetry Baseline</h3>
          <p style={{ color: '#6b7280' }}>Verifying time-series statistical readiness and historical event counts...</p>
        </div>
      )}

      {/* Threshold Status Card */}
      {data && (
        <div className="card" style={{ marginBottom: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <h3 className="card-title">Telemetry Baseline Sufficiency Audit</h3>
              <p className="card-subtitle">Empirical dataset readiness for machine-learning time-series forecasting</p>
            </div>
            <div>
              <span className={`badge ${sufficientData ? 'badge-success' : 'badge-warning'}`} style={{ fontSize: '0.9rem', padding: '0.35rem 0.75rem' }}>
                {sufficientData ? 'Baseline Verified (Ready)' : `Accumulating Baseline (${readinessPct}%)`}
              </span>
            </div>
          </div>

          <div style={{ marginTop: '1.25rem', display: 'flex', gap: '2.5rem', flexWrap: 'wrap' }}>
            <div>
              <span style={{ fontSize: '0.8rem', color: '#6b7280', display: 'block' }}>Verified Events Collected</span>
              <strong style={{ fontSize: '1.2rem', color: '#111827' }}>
                {currentEvents} / {requiredEvents} required
              </strong>
            </div>
            <div>
              <span style={{ fontSize: '0.8rem', color: '#6b7280', display: 'block' }}>Algorithmic Readiness</span>
              <strong style={{ fontSize: '1.2rem', color: sufficientData ? '#10b981' : '#f59e0b' }}>
                {readinessPct}% complete
              </strong>
            </div>
            <div>
              <span style={{ fontSize: '0.8rem', color: '#6b7280', display: 'block' }}>Model Specification</span>
              <strong style={{ fontSize: '1rem', color: '#4b5563' }}>
                ARIMA / Linear Regression
              </strong>
            </div>
          </div>
        </div>
      )}

      {/* Insufficient Data State */}
      {data && !sufficientData && (
        <div className="card" style={{ textAlign: 'center', padding: '4rem 1.5rem', marginBottom: '1.5rem' }}>
          <FiAlertCircle style={{ fontSize: '3.5rem', color: '#f59e0b', marginBottom: '1rem' }} />
          <h2 style={{ fontSize: '1.4rem', color: '#111827', marginBottom: '0.5rem' }}>
            Insufficient historical data for reliable prediction.
          </h2>
          <p style={{ maxWidth: '600px', margin: '0 auto 1.5rem', color: '#4b5563', lineHeight: 1.6 }}>
            In accordance with sound public-service data science principles, time-series forecasting requires a baseline of
            at least {requiredEvents} genuine classification events in the active storage provider. As soon as the baseline is reached,
            predictive algorithms will automatically compute valid 7-day intake forecasts.
          </p>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', padding: '0.6rem 1.25rem', background: '#f3f4f6', borderRadius: '6px', fontSize: '0.85rem', marginBottom: '1.5rem' }}>
            <FiInfo style={{ color: '#0284c7' }} />
            <span>Currently logged: {currentEvents} records in local development storage</span>
          </div>
          <div>
            <Link to="/detect" className="btn btn-primary" style={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
              <FiCamera /> Record Classification Events
            </Link>
          </div>
        </div>
      )}

      {/* Projected Insights Display (When >= 100 records exist) */}
      {data && sufficientData && (
        <div>
          <div className="card">
            <div className="card-header">
              <h3 className="card-title">7-Day Projected Waste Volume</h3>
              <p className="card-subtitle">Empirical trend projection derived from historical event logs</p>
            </div>
            <div style={{ height: '320px', position: 'relative' }}>
              <Line
                data={forecastData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  plugins: { legend: { position: 'top' } },
                  scales: { y: { beginAtZero: false } }
                }}
              />
            </div>
          </div>

          <div className="grid-2" style={{ marginTop: '1.5rem' }}>
            <div className="card">
              <h3 className="card-title">Category Trend Projections</h3>
              <div style={{ marginTop: '1rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                {data.projections?.map((proj, idx) => (
                  <div key={idx} style={{ padding: '0.75rem', background: '#f9fafb', borderRadius: '6px' }}>
                    <strong>{proj.stream}:</strong> {proj.projection}
                  </div>
                )) || (
                  <div style={{ padding: '0.75rem', background: '#f9fafb', borderRadius: '6px' }}>
                    Projections will calibrate dynamically as volume increases.
                  </div>
                )}
              </div>
            </div>

            <div className="card">
              <h3 className="card-title">Recommended Capacity Allocations</h3>
              <div style={{ marginTop: '1rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                <div style={{ padding: '0.75rem', background: '#f9fafb', borderRadius: '6px' }}>
                  <strong>Dry Stream Sorting:</strong> Prioritize paper and plastics clearance during observed intake peaks.
                </div>
                <div style={{ padding: '0.75rem', background: '#f9fafb', borderRadius: '6px' }}>
                  <strong>Compost Stream:</strong> Maintain frequent clearance cycles to manage biological organic material.
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import PWAStatus from './components/PWAStatus';
import DashboardLayout from './layouts/DashboardLayout';
import LandingPage from './pages/public/LandingPage';
import ContactPage from './pages/public/ContactPage';
import DashboardPage from './pages/user/DashboardPage';
import WasteDetectionPage from './pages/user/WasteDetectionPage';
import HistoryPage from './pages/user/HistoryPage';
import AnalyticsPage from './pages/user/AnalyticsPage';
import SanitationPage from './pages/user/SanitationPage';
import AnomalyPage from './pages/user/AnomalyPage';
import PredictionsPage from './pages/user/PredictionsPage';
import WasteAIPage from './pages/user/WasteAIPage';

export default function App() {
  return (
    <>
      <PWAStatus />
      <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/welcome" element={<LandingPage />} />
      <Route path="/contact" element={<ContactPage />} />
      <Route path="/about" element={<LandingPage />} />
      <Route element={<DashboardLayout />}>
        <Route path="dashboard" element={<DashboardPage />} />
        <Route path="detect" element={<WasteDetectionPage />} />
        <Route path="history" element={<HistoryPage />} />
        <Route path="analytics" element={<AnalyticsPage />} />
        <Route path="sanitation" element={<SanitationPage />} />
        <Route path="anomalies" element={<AnomalyPage />} />
        <Route path="predictions" element={<PredictionsPage />} />
        <Route path="wasteai" element={<WasteAIPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}

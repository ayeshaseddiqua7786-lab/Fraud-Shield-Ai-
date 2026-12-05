import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import LandingPage from './pages/LandingPage';
import DashboardPage from './pages/DashboardPage';
import PhoneLookupPage from './pages/PhoneLookupPage';
import ScanMessagePage from './pages/ScanMessagePage';
import ScanUrlPage from './pages/ScanUrlPage';
import ScanEmailPage from './pages/ScanEmailPage';
import ScanScreenshotPage from './pages/ScanScreenshotPage';
import ScanAudioPage from './pages/ScanAudioPage';
import DemoPage from './pages/DemoPage';
import ReportsPage from './pages/ReportsPage';
import HistoryPage from './pages/HistoryPage';
import EducationPage from './pages/EducationPage';
import SettingsPage from './pages/SettingsPage';
import AuthPage from './pages/AuthPage';

function ProtectedRoute({ children }) {
  return localStorage.getItem('fraud_shield_token') ? children : <Navigate to="/auth" replace />;
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/auth" element={<AuthPage />} />
        <Route element={<Layout />}>
          <Route path="/demo" element={<DemoPage />} />
        </Route>
        <Route element={<ProtectedRoute><Layout /></ProtectedRoute>}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/phone-lookup" element={<PhoneLookupPage />} />
          <Route path="/scan/message" element={<ScanMessagePage />} />
          <Route path="/scan/url" element={<ScanUrlPage />} />
          <Route path="/scan/email" element={<ScanEmailPage />} />
          <Route path="/scan/screenshot" element={<ScanScreenshotPage />} />
          <Route path="/scan/audio" element={<ScanAudioPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/education" element={<EducationPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

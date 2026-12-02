import { useEffect, useState } from 'react';
import { FiWifi, FiWifiOff, FiDownload } from 'react-icons/fi';

export default function PWAStatus() {
  const [online, setOnline] = useState(navigator.onLine);
  const [installPrompt, setInstallPrompt] = useState(null);

  useEffect(() => {
    const handleOnline = () => setOnline(true);
    const handleOffline = () => setOnline(false);
    const handleBeforeInstall = (event) => {
      event.preventDefault();
      setInstallPrompt(event);
    };

    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);
    window.addEventListener('beforeinstallprompt', handleBeforeInstall);
    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
      window.removeEventListener('beforeinstallprompt', handleBeforeInstall);
    };
  }, []);

  const install = async () => {
    if (!installPrompt) return;
    await installPrompt.prompt();
    await installPrompt.userChoice;
    setInstallPrompt(null);
  };

  return (
    <div className="pwa-status" role="status" aria-live="polite">
      {!online && (
        <span className="pwa-status-pill pwa-offline"><FiWifiOff aria-hidden="true" /> Offline</span>
      )}
      {online && installPrompt && (
        <button type="button" className="pwa-status-pill pwa-install" onClick={install}>
          <FiDownload aria-hidden="true" /> Install App
        </button>
      )}
      {online && !installPrompt && (
        <span className="pwa-status-pill pwa-online"><FiWifi aria-hidden="true" /> Online</span>
      )}
    </div>
  );
}

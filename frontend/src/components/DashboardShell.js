import { useState } from 'react';
import { Button } from './ui/button';
import { LogOut, Moon, Sun, QrCode } from 'lucide-react';
import QRCodeModal from './QRCodeModal';

/*
 * Extract Class: the frame both dashboards used to copy — loading spinner,
 * exhibition badge, header (title, welcome line, QR / dark-mode / logout buttons)
 * and the QR modal. Page-specific buttons go in `actions`, page-specific
 * dialogs in `overlays`, and the page body in `children`.
 */

export const LoadingScreen = () => (
  <div className="min-h-screen flex items-center justify-center">
    <div className="spinner"></div>
  </div>
);

const DashboardShell = ({ title, session, display, actions = null, overlays = null, children }) => {
  const [showQRModal, setShowQRModal] = useState(false);
  const { darkMode, setDarkMode, exhibitionMode } = display;

  return (
    <div className="min-h-screen p-6">
      {exhibitionMode && (
        <div className="exhibition-badge">Exhibition Mode Active</div>
      )}

      {/* Header */}
      <div className="max-w-7xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">{title}</h1>
            <p className="text-gray-600 dark:text-gray-400 mt-1">Welcome, {session.user.name}</p>
          </div>
          <div className="flex items-center gap-3">
            <Button
              onClick={() => setShowQRModal(true)}
              variant="outline"
              size="sm"
              data-testid="qr-code-button"
            >
              <QrCode className="w-4 h-4 mr-2" />
              QR Login
            </Button>
            {actions}
            <button
              onClick={() => setDarkMode(!darkMode)}
              className="bg-white dark:bg-slate-800 p-2 rounded-lg shadow hover:shadow-lg"
              data-testid="dark-mode-toggle"
            >
              {darkMode ? <Sun className="w-5 h-5 text-yellow-500" /> : <Moon className="w-5 h-5 text-slate-700" />}
            </button>
            <Button onClick={session.logout} variant="outline" data-testid="logout-button">
              <LogOut className="w-4 h-4 mr-2" />
              Logout
            </Button>
          </div>
        </div>

        {children}
      </div>

      {overlays}

      {/* QR Code Modal */}
      <QRCodeModal open={showQRModal} onClose={() => setShowQRModal(false)} />
    </div>
  );
};

export default DashboardShell;

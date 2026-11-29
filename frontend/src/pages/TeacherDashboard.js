import { useState, useEffect } from 'react';
import { Button } from '../components/ui/button';
import { toast } from 'sonner';
import { RefreshCw, Clock } from 'lucide-react';
import TimetableGrid from '../components/TimetableGrid';
import ChangeLogPanel from '../components/ChangeLogPanel';
import DashboardShell, { LoadingScreen } from '../components/DashboardShell';
import { schedulesApi, settingsApi, changelogsApi } from '../api/client';
import { hoursSince } from '../lib/time';

const TeacherDashboard = ({ session, display }) => {
  const [schedules, setSchedules] = useState([]);
  const [breakAfter, setBreakAfter] = useState(3);
  const [changelogs, setChangelogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastRefresh, setLastRefresh] = useState(new Date());

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [mySchedules, breakPeriod, myChangelogs] = await Promise.all([
        schedulesApi.list(),
        settingsApi.breakAfter(),
        changelogsApi.list()
      ]);

      setSchedules(mySchedules);
      setBreakAfter(breakPeriod);
      setChangelogs(myChangelogs);
      setLastRefresh(new Date());
    } catch (error) {
      toast.error('Failed to load schedule');
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = () => {
    setLoading(true);
    fetchData();
    toast.success('Schedule refreshed');
  };

  const isRecentChange = (updatedAt) => {
    return hoursSince(updatedAt) < 24; // Highlight changes within last 24 hours
  };

  if (loading) {
    return <LoadingScreen />;
  }

  return (
    <DashboardShell
      title="My Schedule"
      session={session}
      display={display}
      actions={
        <Button
          onClick={handleRefresh}
          variant="outline"
          size="sm"
          data-testid="refresh-button"
        >
          <RefreshCw className="w-4 h-4 mr-2" />
          Refresh
        </Button>
      }
    >
      {/* Alert for recent changes */}
      {changelogs.length > 0 && (
        <div className="bg-orange-50 dark:bg-orange-900/20 border border-orange-200 dark:border-orange-800 rounded-xl p-4 mb-6">
          <div className="flex items-start gap-3">
            <div className="bg-orange-100 dark:bg-orange-900 p-2 rounded-lg">
              <Clock className="w-5 h-5 text-orange-600 dark:text-orange-400" />
            </div>
            <div>
              <h3 className="font-semibold text-orange-900 dark:text-orange-300">Schedule Updates</h3>
              <p className="text-sm text-orange-700 dark:text-orange-400 mt-1">
                You have {changelogs.length} recent schedule change{changelogs.length !== 1 ? 's' : ''}.
                Updated entries are highlighted in orange.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Main content grid */}
      <div className="grid lg:grid-cols-3 gap-6">
        {/* Timetable */}
        <div className="lg:col-span-2">
          <div className="glass p-6 rounded-2xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white">Weekly Timetable</h2>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                Last updated: {lastRefresh.toLocaleTimeString()}
              </p>
            </div>

            <TimetableGrid
              schedules={schedules}
              breakAfter={breakAfter}
              isRecentChange={isRecentChange}
              isAdmin={false}
            />

            {schedules.length === 0 && (
              <div className="text-center py-12">
                <p className="text-gray-500 dark:text-gray-400">No schedule assigned yet</p>
              </div>
            )}
          </div>
        </div>

        {/* Change log panel */}
        <div className="lg:col-span-1">
          <ChangeLogPanel changelogs={changelogs} />
        </div>
      </div>
    </DashboardShell>
  );
};

export default TeacherDashboard;

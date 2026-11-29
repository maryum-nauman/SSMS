import { useState, useEffect } from 'react';
import { toast } from 'sonner';
import { usersApi, schedulesApi, settingsApi } from '../../api/client';

/*
 * Extract Class (as a React hook): the admin dashboard's server data — teachers,
 * lessons and break setting — with the methods that load and change it.
 */
const useAdminData = () => {
  const [teachers, setTeachers] = useState([]);
  const [schedules, setSchedules] = useState([]);
  const [breakAfter, setBreakAfter] = useState(3);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [users, allSchedules, breakPeriod] = await Promise.all([
        usersApi.list(),
        schedulesApi.list(),
        settingsApi.breakAfter()
      ]);

      setTeachers(users.filter(u => u.role === 'teacher'));
      setSchedules(allSchedules);
      setBreakAfter(breakPeriod);
    } catch (error) {
      toast.error('Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  /*
   * Extract Method: the try -> request -> success toast -> reload -> error toast
   * sequence that eight handlers repeated. `failureText` receives the error so a
   * handler can show the server's message.
   */
  const perform = async (request, successText, failureText, afterSuccess = () => {}) => {
    try {
      await request();
      toast.success(successText);
      afterSuccess();
      fetchData();
    } catch (error) {
      toast.error(failureText(error));
    }
  };

  return { teachers, schedules, breakAfter, setBreakAfter, loading, perform };
};

export default useAdminData;

import { useState } from 'react';
import { Tabs, TabsList, TabsTrigger } from '../components/ui/tabs';
import { toast } from 'sonner';
import { Users, Calendar, Settings as SettingsIcon } from 'lucide-react';
import DashboardShell, { LoadingScreen } from '../components/DashboardShell';
import { usersApi, schedulesApi, settingsApi, demoApi, errorMessage } from '../api/client';
import useAdminData from './admin/useAdminData';
import ScheduleTab from './admin/ScheduleTab';
import TeachersTab from './admin/TeachersTab';
import SettingsTab from './admin/SettingsTab';
import AddTeacherDialog from './admin/AddTeacherDialog';
import EditScheduleDialog from './admin/EditScheduleDialog';

const EMPTY_TEACHER = { username: '', password: '', name: '' };

// Extract Method: ask the admin for the new lesson; null when either answer is missing.
const promptForLesson = () => {
  const subject = prompt('Enter subject name:');
  const className = prompt('Enter class name:');
  return subject && className ? { subject, className } : null;
};

const AdminDashboard = ({ session, display }) => {
  const { teachers, schedules, breakAfter, setBreakAfter, loading, perform } = useAdminData();
  const [showAddTeacher, setShowAddTeacher] = useState(false);
  const [showEditSchedule, setShowEditSchedule] = useState(false);
  const [selectedTeacher, setSelectedTeacher] = useState(null);
  const [selectedSchedule, setSelectedSchedule] = useState(null);
  const [newTeacher, setNewTeacher] = useState(EMPTY_TEACHER);

  const handleAddTeacher = (e) => {
    e.preventDefault();
    perform(
      () => usersApi.create(newTeacher),
      'Teacher added successfully',
      (error) => errorMessage(error, 'Failed to add teacher'),
      () => {
        setShowAddTeacher(false);
        setNewTeacher(EMPTY_TEACHER);
      }
    );
  };

  const handleDeleteTeacher = (teacherId) => {
    if (!window.confirm('Are you sure you want to delete this teacher?')) return;
    perform(() => usersApi.remove(teacherId), 'Teacher deleted successfully', () => 'Failed to delete teacher');
  };

  const handleUpdateBreak = async (value) => {
    try {
      await settingsApi.setBreakAfter(value);
      setBreakAfter(value);
      toast.success(`Break period updated to after Period ${value}`);
    } catch (error) {
      toast.error('Failed to update break period');
    }
  };

  const handleScheduleClick = (schedule) => {
    setSelectedSchedule(schedule);
    setShowEditSchedule(true);
  };

  const handleUpdateSchedule = (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const updateData = {
      subject: formData.get('subject'),
      class_name: formData.get('class_name')
    };
    perform(
      () => schedulesApi.update(selectedSchedule.id, updateData),
      'Schedule updated successfully',
      (error) => errorMessage(error, 'Failed to update schedule'),
      () => setShowEditSchedule(false)
    );
  };

  const handleAddScheduleEntry = (day, period) => {
    if (!selectedTeacher) {
      toast.error('Please select a teacher first');
      return;
    }

    const teacher = teachers.find(t => t.id === selectedTeacher);
    const lesson = promptForLesson();
    if (!lesson) return;

    perform(
      () => schedulesApi.create({
        teacher_id: teacher.id,
        teacher_name: teacher.name,
        day,
        period,
        subject: lesson.subject,
        class_name: lesson.className
      }),
      'Schedule entry added',
      (error) => errorMessage(error, 'Failed to add schedule')
    );
  };

  const handleDeleteSchedule = (scheduleId) => {
    if (!window.confirm('Delete this schedule entry?')) return;
    perform(
      () => schedulesApi.remove(scheduleId),
      'Schedule deleted',
      () => 'Failed to delete schedule',
      () => setShowEditSchedule(false)
    );
  };

  const handleLoadDemoSchedules = () => {
    if (!window.confirm('This will replace all existing schedules with demo data. Continue?')) return;
    perform(demoApi.loadSchedules, 'Demo schedules loaded successfully!', () => 'Failed to load demo schedules');
  };

  const handleClearAllSchedules = () => {
    if (!window.confirm('This will delete ALL schedules and changelogs. Are you sure?')) return;
    perform(demoApi.clearSchedules, 'All schedules cleared', () => 'Failed to clear schedules');
  };

  if (loading) {
    return <LoadingScreen />;
  }

  return (
    <DashboardShell
      title="Admin Dashboard"
      session={session}
      display={display}
      overlays={<>
        <AddTeacherDialog
          open={showAddTeacher}
          onOpenChange={setShowAddTeacher}
          teacher={newTeacher}
          setTeacher={setNewTeacher}
          onSubmit={handleAddTeacher}
        />
        <EditScheduleDialog
          open={showEditSchedule}
          onOpenChange={setShowEditSchedule}
          schedule={selectedSchedule}
          onSubmit={handleUpdateSchedule}
          onDelete={handleDeleteSchedule}
        />
      </>}
    >
      <Tabs defaultValue="schedules" className="space-y-6">
        <TabsList className="bg-white dark:bg-slate-800 shadow-sm">
          <TabsTrigger value="schedules" data-testid="schedules-tab">
            <Calendar className="w-4 h-4 mr-2" />
            Schedules
          </TabsTrigger>
          <TabsTrigger value="teachers" data-testid="teachers-tab">
            <Users className="w-4 h-4 mr-2" />
            Teachers
          </TabsTrigger>
          <TabsTrigger value="settings" data-testid="settings-tab">
            <SettingsIcon className="w-4 h-4 mr-2" />
            Settings
          </TabsTrigger>
        </TabsList>

        <ScheduleTab
          teachers={teachers}
          schedules={schedules}
          breakAfter={breakAfter}
          selectedTeacher={selectedTeacher}
          onSelectTeacher={setSelectedTeacher}
          onLessonClick={handleScheduleClick}
          onEmptyCellClick={handleAddScheduleEntry}
        />
        <TeachersTab
          teachers={teachers}
          onAddClick={() => setShowAddTeacher(true)}
          onDelete={handleDeleteTeacher}
        />
        <SettingsTab
          breakAfter={breakAfter}
          onSetBreak={handleUpdateBreak}
          onLoadDemo={handleLoadDemoSchedules}
          onClearAll={handleClearAllSchedules}
        />
      </Tabs>
    </DashboardShell>
  );
};

export default AdminDashboard;

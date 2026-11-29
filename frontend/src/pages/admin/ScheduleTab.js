import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { TabsContent } from '../../components/ui/tabs';
import TimetableGrid from '../../components/TimetableGrid';

// Extract Class: the "Schedules" tab of the admin dashboard.
const ScheduleTab = ({ teachers, schedules, breakAfter, selectedTeacher, onSelectTeacher, onLessonClick, onEmptyCellClick }) => (
  <TabsContent value="schedules" className="space-y-4">
    <div className="glass p-6 rounded-2xl">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white">Manage Timetable</h2>
        <div className="flex items-center gap-3">
          <Label className="text-sm text-gray-600 dark:text-gray-400">Select Teacher:</Label>
          <Select value={selectedTeacher} onValueChange={onSelectTeacher}>
            <SelectTrigger className="w-48" data-testid="teacher-select">
              <SelectValue placeholder="Choose teacher" />
            </SelectTrigger>
            <SelectContent>
              {teachers.map(teacher => (
                <SelectItem key={teacher.id} value={teacher.id}>
                  {teacher.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      <TimetableGrid
        schedules={schedules.filter(s => !selectedTeacher || s.teacher_id === selectedTeacher)}
        breakAfter={breakAfter}
        onCellClick={onLessonClick}
        onEmptyCellClick={onEmptyCellClick}
        isAdmin={true}
      />
    </div>
  </TabsContent>
);

export default ScheduleTab;

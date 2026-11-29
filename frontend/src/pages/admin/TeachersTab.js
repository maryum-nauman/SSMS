import { Button } from '../../components/ui/button';
import { TabsContent } from '../../components/ui/tabs';
import { Plus, Trash2 } from 'lucide-react';

// Extract Class: the "Teachers" tab of the admin dashboard.
const TeachersTab = ({ teachers, onAddClick, onDelete }) => (
  <TabsContent value="teachers" className="space-y-4">
    <div className="glass p-6 rounded-2xl">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white">Teacher Management</h2>
        <Button onClick={onAddClick} data-testid="add-teacher-button">
          <Plus className="w-4 h-4 mr-2" />
          Add Teacher
        </Button>
      </div>

      <div className="grid gap-4">
        {teachers.map(teacher => (
          <div key={teacher.id} className="flex items-center justify-between p-4 bg-white dark:bg-slate-800 rounded-xl border border-gray-200 dark:border-slate-700">
            <div>
              <p className="font-semibold text-gray-900 dark:text-white">{teacher.name}</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">@{teacher.username}</p>
            </div>
            <Button
              onClick={() => onDelete(teacher.id)}
              variant="destructive"
              size="sm"
              data-testid={`delete-teacher-${teacher.id}`}
            >
              <Trash2 className="w-4 h-4" />
            </Button>
          </div>
        ))}
      </div>
    </div>
  </TabsContent>
);

export default TeachersTab;

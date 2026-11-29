import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '../../components/ui/dialog';
import { Trash2 } from 'lucide-react';

// Extract Class: the "Edit Schedule" dialog (edit subject/class or delete the lesson).
const EditScheduleDialog = ({ open, onOpenChange, schedule, onSubmit, onDelete }) => (
  <Dialog open={open} onOpenChange={onOpenChange}>
    <DialogContent>
      <DialogHeader>
        <DialogTitle>Edit Schedule</DialogTitle>
        <DialogDescription>
          {schedule && `${schedule.day}, Period ${schedule.period}`}
        </DialogDescription>
      </DialogHeader>
      {schedule && (
        <form onSubmit={onSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="subject">Subject</Label>
            <Input
              id="subject"
              name="subject"
              defaultValue={schedule.subject}
              required
              data-testid="edit-subject-input"
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="class_name">Class</Label>
            <Input
              id="class_name"
              name="class_name"
              defaultValue={schedule.class_name}
              required
              data-testid="edit-class-input"
            />
          </div>
          <div className="flex justify-between">
            <Button
              type="button"
              variant="destructive"
              onClick={() => onDelete(schedule.id)}
              data-testid="delete-schedule-button"
            >
              <Trash2 className="w-4 h-4 mr-2" />
              Delete
            </Button>
            <div className="flex gap-2">
              <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
                Cancel
              </Button>
              <Button type="submit" data-testid="save-schedule-button">
                Save Changes
              </Button>
            </div>
          </div>
        </form>
      )}
    </DialogContent>
  </Dialog>
);

export default EditScheduleDialog;

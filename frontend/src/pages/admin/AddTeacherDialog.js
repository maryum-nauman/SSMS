import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '../../components/ui/dialog';

// Extract Class: the "Add New Teacher" form dialog.
const AddTeacherDialog = ({ open, onOpenChange, teacher, setTeacher, onSubmit }) => (
  <Dialog open={open} onOpenChange={onOpenChange}>
    <DialogContent>
      <DialogHeader>
        <DialogTitle>Add New Teacher</DialogTitle>
        <DialogDescription>Create a new teacher account</DialogDescription>
      </DialogHeader>
      <form onSubmit={onSubmit} className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="name">Full Name</Label>
          <Input
            id="name"
            value={teacher.name}
            onChange={(e) => setTeacher({...teacher, name: e.target.value})}
            required
            data-testid="teacher-name-input"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="username">Username</Label>
          <Input
            id="username"
            value={teacher.username}
            onChange={(e) => setTeacher({...teacher, username: e.target.value})}
            required
            data-testid="teacher-username-input"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">Password</Label>
          <Input
            id="password"
            type="password"
            value={teacher.password}
            onChange={(e) => setTeacher({...teacher, password: e.target.value})}
            required
            data-testid="teacher-password-input"
          />
        </div>
        <div className="flex justify-end gap-2">
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button type="submit" data-testid="submit-add-teacher">
            Add Teacher
          </Button>
        </div>
      </form>
    </DialogContent>
  </Dialog>
);

export default AddTeacherDialog;

import {
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
  MenuItem,
  TextField
} from "@mui/material";
import { FormEvent, useState } from "react";
import { PurchaseRequestPayload } from "../api/client";

interface NewRequestDialogProps {
  open: boolean;
  onClose: () => void;
  onSubmit: (payload: PurchaseRequestPayload) => void;
}

const defaultForm: PurchaseRequestPayload = {
  title: "",
  description: "",
  requester_email: "",
  amount: 0,
  currency: "USD",
  vendor_ids: [],
  priority: "MEDIUM",
  approvals: []
};

export const NewRequestDialog = ({ open, onClose, onSubmit }: NewRequestDialogProps) => {
  const [form, setForm] = useState<PurchaseRequestPayload>(defaultForm);

  const updateField = (field: keyof PurchaseRequestPayload, value: unknown) => {
    setForm((prev) => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    onSubmit(form);
    setForm(defaultForm);
    onClose();
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>New Purchase Request</DialogTitle>
      <Box component="form" onSubmit={handleSubmit}>
        <DialogContent dividers>
          <Grid container spacing={2}>
            <Grid item xs={12}>
              <TextField
                label="Title"
                fullWidth
                value={form.title}
                onChange={(e) => updateField("title", e.target.value)}
                required
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                label="Description"
                fullWidth
                multiline
                minRows={3}
                value={form.description}
                onChange={(e) => updateField("description", e.target.value)}
                required
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                label="Requester Email"
                fullWidth
                value={form.requester_email}
                onChange={(e) => updateField("requester_email", e.target.value)}
                required
              />
            </Grid>
            <Grid item xs={3}>
              <TextField
                label="Amount"
                fullWidth
                type="number"
                value={form.amount}
                onChange={(e) => updateField("amount", Number(e.target.value))}
                required
              />
            </Grid>
            <Grid item xs={3}>
              <TextField
                label="Currency"
                fullWidth
                value={form.currency}
                onChange={(e) => updateField("currency", e.target.value)}
                required
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                label="Category"
                fullWidth
                value={form.category ?? ""}
                onChange={(e) => updateField("category", e.target.value)}
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                label="Priority"
                fullWidth
                select
                value={form.priority}
                onChange={(e) => updateField("priority", e.target.value)}
              >
                <MenuItem value="LOW">Low</MenuItem>
                <MenuItem value="MEDIUM">Medium</MenuItem>
                <MenuItem value="HIGH">High</MenuItem>
              </TextField>
            </Grid>
            <Grid item xs={12}>
              <TextField
                label="Vendor IDs (comma separated)"
                fullWidth
                value={form.vendor_ids.join(", ")}
                onChange={(e) =>
                  updateField(
                    "vendor_ids",
                    e.target.value
                      .split(",")
                      .map((value) => value.trim())
                      .filter(Boolean)
                  )
                }
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                label="Notes"
                fullWidth
                multiline
                minRows={2}
                value={form.notes ?? ""}
                onChange={(e) => updateField("notes", e.target.value)}
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={onClose}>Cancel</Button>
          <Button type="submit" variant="contained">
            Submit
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  );
};


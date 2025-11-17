import {
  Avatar,
  Box,
  Chip,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Tooltip,
  Typography
} from "@mui/material";
import { PurchaseRequest } from "../types";

interface PurchaseRequestTableProps {
  requests: PurchaseRequest[];
}

const statusColor: Record<string, "default" | "primary" | "success" | "error" | "warning" | "info"> = {
  DRAFT: "default",
  SUBMITTED: "info",
  UNDER_REVIEW: "warning",
  APPROVED: "success",
  REJECTED: "error",
  ORDERED: "primary",
  CLOSED: "default"
};

export const PurchaseRequestTable = ({ requests }: PurchaseRequestTableProps) => (
  <Paper elevation={2} sx={{ p: 2 }}>
    <Typography variant="h6" gutterBottom>
      Active Purchase Requests
    </Typography>
    <Table size="small">
      <TableHead>
        <TableRow>
          <TableCell>Title</TableCell>
          <TableCell>Requester</TableCell>
          <TableCell>Amount</TableCell>
          <TableCell>Status</TableCell>
          <TableCell>Approvals</TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {requests.map((request) => (
          <TableRow key={request.id}>
            <TableCell>
              <Typography variant="subtitle2">{request.title}</Typography>
              <Typography variant="body2" color="text.secondary" noWrap>
                {request.description}
              </Typography>
            </TableCell>
            <TableCell>
              <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                <Avatar sx={{ width: 28, height: 28 }}>
                  {request.requester_email.charAt(0).toUpperCase()}
                </Avatar>
                <Typography variant="body2">{request.requester_email}</Typography>
              </Box>
            </TableCell>
            <TableCell>
              <Typography variant="body2">
                {request.currency} {request.amount.toLocaleString()}
              </Typography>
            </TableCell>
            <TableCell>
              <Chip label={request.status} color={statusColor[request.status] ?? "default"} size="small" />
            </TableCell>
            <TableCell>
              <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap" }}>
                {request.approvals.map((approval) => (
                  <Tooltip
                    key={approval.id}
                    title={`${approval.stage} • ${approval.approver_email}`}
                    placement="top"
                  >
                    <Chip
                      label={approval.stage}
                      size="small"
                      color={approval.decision === "APPROVED" ? "success" : "default"}
                      variant={approval.decision ? "filled" : "outlined"}
                    />
                  </Tooltip>
                ))}
              </Box>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  </Paper>
);


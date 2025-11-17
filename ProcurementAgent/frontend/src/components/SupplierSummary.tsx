import {
  Avatar,
  Box,
  Card,
  CardContent,
  Chip,
  LinearProgress,
  Stack,
  Typography
} from "@mui/material";
import { Supplier } from "../types";

interface SupplierSummaryProps {
  suppliers: Supplier[];
}

const riskColor: Record<string, "success" | "warning" | "error" | "info"> = {
  LOW: "success",
  MEDIUM: "warning",
  HIGH: "error"
};

export const SupplierSummary = ({ suppliers }: SupplierSummaryProps) => (
  <Stack direction="column" spacing={2}>
    {suppliers.map((supplier) => (
      <Card key={supplier.id} elevation={1}>
        <CardContent>
          <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
            <Avatar>{supplier.name.charAt(0)}</Avatar>
            <Box sx={{ flexGrow: 1 }}>
              <Typography variant="subtitle1">{supplier.name}</Typography>
              <Typography variant="body2" color="text.secondary">
                Spend YTD: ${supplier.spend_ytd.toLocaleString()}
              </Typography>
            </Box>
            <Chip
              label={`Risk: ${supplier.risk_rating}`}
              color={riskColor[supplier.risk_rating] ?? "info"}
              size="small"
            />
          </Box>
          <Box sx={{ mt: 2 }}>
            <Typography variant="body2" fontWeight={500}>
              Capability Coverage
            </Typography>
            <LinearProgress
              variant="determinate"
              value={Math.min(100, supplier.capabilities.length * 20)}
              sx={{ mt: 1, height: 8, borderRadius: 4 }}
            />
            <Box sx={{ mt: 1, display: "flex", gap: 1, flexWrap: "wrap" }}>
              {supplier.capabilities.slice(0, 5).map((capability) => (
                <Chip key={capability} label={capability} size="small" variant="outlined" />
              ))}
            </Box>
          </Box>
        </CardContent>
      </Card>
    ))}
  </Stack>
);


import {
  AppBar,
  Box,
  Button,
  Container,
  Grid,
  Toolbar,
  Typography,
  useTheme
} from "@mui/material";
import { useState } from "react";
import { PurchaseRequestPayload } from "./api/client";
import { AgentChatPanel } from "./components/AgentChatPanel";
import { NewRequestDialog } from "./components/NewRequestDialog";
import { PurchaseRequestTable } from "./components/PurchaseRequestTable";
import { SupplierSummary } from "./components/SupplierSummary";
import { useAgentChat } from "./hooks/useAgentChat";
import { useCreatePurchaseRequest, usePurchaseRequests } from "./hooks/usePurchaseRequests";
import { useSuppliers } from "./hooks/useSuppliers";

const App = () => {
  const theme = useTheme();
  const [dialogOpen, setDialogOpen] = useState(false);

  const { data: requests = [], isLoading: loadingRequests } = usePurchaseRequests();
  const { data: suppliers = [], isLoading: loadingSuppliers } = useSuppliers();
  const createRequest = useCreatePurchaseRequest();
  const agentChat = useAgentChat();

  const handleCreate = (payload: PurchaseRequestPayload) => {
    createRequest.mutate(payload);
  };

  const handleSendMessage = (message: string) => {
    agentChat.sendMessage(message);
  };

  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1 }}>
            Procurement Agent Control Tower
          </Typography>
          <Button color="inherit" onClick={() => setDialogOpen(true)}>
            New Request
          </Button>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            {loadingRequests ? (
              <Box
                sx={{
                  p: 4,
                  bgcolor: theme.palette.grey[100],
                  borderRadius: 2,
                  textAlign: "center"
                }}
              >
                <Typography variant="body1">Loading purchase requests…</Typography>
              </Box>
            ) : (
              <PurchaseRequestTable requests={requests} />
            )}
          </Grid>
          <Grid item xs={12} md={4}>
            {loadingSuppliers ? (
              <Box
                sx={{
                  p: 4,
                  bgcolor: theme.palette.grey[100],
                  borderRadius: 2,
                  textAlign: "center"
                }}
              >
                <Typography variant="body1">Loading supplier insights…</Typography>
              </Box>
            ) : (
              <SupplierSummary suppliers={suppliers} />
            )}
          </Grid>
          <Grid item xs={12}>
            <AgentChatPanel
              conversation={agentChat.response}
              sendMessage={handleSendMessage}
              isLoading={agentChat.isLoading}
            />
          </Grid>
        </Grid>
      </Container>

      <NewRequestDialog open={dialogOpen} onClose={() => setDialogOpen(false)} onSubmit={handleCreate} />
    </>
  );
};

export default App;


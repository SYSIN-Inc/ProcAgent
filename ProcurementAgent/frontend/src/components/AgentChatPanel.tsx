import {
  Box,
  Button,
  CircularProgress,
  Divider,
  List,
  ListItem,
  ListItemText,
  Paper,
  Stack,
  TextField,
  Typography
} from "@mui/material";
import { FormEvent, useState } from "react";
import { AgentChatResponse } from "../types";

interface AgentChatPanelProps {
  conversation?: AgentChatResponse;
  sendMessage: (message: string) => void;
  isLoading: boolean;
}

export const AgentChatPanel = ({ conversation, sendMessage, isLoading }: AgentChatPanelProps) => {
  const [input, setInput] = useState("");

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    if (!input.trim()) {
      return;
    }
    sendMessage(input.trim());
    setInput("");
  };

  return (
    <Paper elevation={2} sx={{ p: 2, height: "100%", display: "flex", flexDirection: "column" }}>
      <Typography variant="h6" gutterBottom>
        Procurement Co-Pilot
      </Typography>

      <Box
        sx={{
          flexGrow: 1,
          overflowY: "auto",
          display: "flex",
          flexDirection: "column",
          gap: 2,
          pb: 2
        }}
      >
        {conversation?.messages.map((message) => (
          <Box
            key={message.id}
            sx={{
              alignSelf: message.role === "user" ? "flex-end" : "flex-start",
              bgcolor: message.role === "user" ? "primary.light" : "grey.100",
              color: message.role === "user" ? "primary.contrastText" : "text.primary",
              p: 2,
              borderRadius: 2,
              maxWidth: "80%",
              whiteSpace: "pre-wrap"
            }}
          >
            <Typography variant="body2">{message.content}</Typography>
          </Box>
        ))}

        {isLoading && (
          <Stack direction="row" justifyContent="center">
            <CircularProgress size={24} />
          </Stack>
        )}
      </Box>

      {conversation?.suggested_actions && conversation.suggested_actions.length > 0 && (
        <>
          <Divider sx={{ my: 2 }} />
          <Typography variant="subtitle2" gutterBottom>
            Suggested Actions
          </Typography>
          <List dense>
            {conversation.suggested_actions.map((action) => (
              <ListItem key={action} disableGutters>
                <ListItemText primary={action} />
              </ListItem>
            ))}
          </List>
        </>
      )}

      <Box component="form" onSubmit={handleSubmit} sx={{ mt: 2, display: "flex", gap: 1 }}>
        <TextField
          fullWidth
          placeholder="Ask about suppliers, approvals, or next steps..."
          value={input}
          onChange={(event) => setInput(event.target.value)}
          disabled={isLoading}
        />
        <Button type="submit" variant="contained" disabled={isLoading}>
          Send
        </Button>
      </Box>
    </Paper>
  );
};


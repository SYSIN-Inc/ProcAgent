import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { apiClient } from "../api/client";
import { AgentChatResponse } from "../types";

interface AgentChatPayload {
  session_id?: string;
  user_message: string;
  context?: Record<string, unknown>;
}

export const useAgentChat = () => {
  const [sessionId, setSessionId] = useState<string | undefined>();

  const mutation = useMutation({
    mutationFn: async (payload: AgentChatPayload) => {
      const response = await apiClient.post<AgentChatResponse>("/api/agent/chat", payload);
      return response.data;
    },
    onSuccess: (data) => {
      setSessionId(data.session_id);
    }
  });

  const sendMessage = (message: string, context?: Record<string, unknown>) => {
    mutation.mutate({
      session_id: sessionId,
      user_message: message,
      context
    });
  };

  return {
    sendMessage,
    sessionId,
    response: mutation.data,
    isLoading: mutation.isPending,
    error: mutation.error
  };
};


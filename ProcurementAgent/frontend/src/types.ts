export interface Approval {
  id: string;
  stage: string;
  approver_email: string;
  decision?: string | null;
  decision_reason?: string | null;
  decided_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface PurchaseRequest {
  id: string;
  title: string;
  description: string;
  requester_email: string;
  amount: number;
  currency: string;
  cost_center?: string | null;
  category?: string | null;
  priority: string;
  status: string;
  vendor_ids: string[];
  needed_by?: string | null;
  notes?: string | null;
  approvals: Approval[];
  created_at: string;
  updated_at: string;
}

export interface Supplier {
  id: string;
  name: string;
  website?: string | null;
  contact_email?: string | null;
  risk_rating: string;
  spend_ytd: number;
  capabilities: string[];
  tags: string[];
  metadata: Record<string, string>;
  created_at: string;
  updated_at: string;
}

export interface AgentMessage {
  id: string;
  role: "user" | "assistant" | string;
  content: string;
  created_at: string;
}

export interface AgentChatResponse {
  session_id: string;
  messages: AgentMessage[];
  suggested_actions: string[];
  procurement_summary?: string | null;
}


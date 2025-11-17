import axios from "axios";

const baseURL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export const apiClient = axios.create({
  baseURL,
  headers: {
    "Content-Type": "application/json"
  }
});

export interface PurchaseRequestPayload {
  title: string;
  description: string;
  requester_email: string;
  amount: number;
  currency: string;
  vendor_ids: string[];
  priority: string;
  category?: string;
  cost_center?: string;
  needed_by?: string;
  notes?: string;
  approvals?: Array<{
    stage: string;
    approver_email: string;
  }>;
}
*** End Patch


import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient, PurchaseRequestPayload } from "../api/client";
import { PurchaseRequest } from "../types";

const PURCHASE_REQUESTS_KEY = ["purchase-requests"];

export const usePurchaseRequests = () => {
  return useQuery({
    queryKey: PURCHASE_REQUESTS_KEY,
    queryFn: async () => {
      const response = await apiClient.get<PurchaseRequest[]>("/api/procurement/requests");
      return response.data;
    },
    staleTime: 60_000
  });
};

export const useCreatePurchaseRequest = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: PurchaseRequestPayload) => {
      const response = await apiClient.post<PurchaseRequest>("/api/procurement/requests", payload);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: PURCHASE_REQUESTS_KEY });
    }
  });
};

